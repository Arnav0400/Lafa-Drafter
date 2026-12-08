# Making AR models faster with Flows

In [Large Flow Language Models](https://arxiv.org/abs/2610.28559), we showed that a continuous flow model can draft multiple tokens in parallel and verify those drafts autoregressively within the same model. LAFA 7B reached **2.54× the throughput of an autoregressive baseline at same average accuracy** across IFEval, GSM8K, and HumanEval, measured on one H100 at batch size one.

Here, we extend flow drafting to a larger target: **Qwen3.8-27B**. Our LAFA drafter delivers up to **38.5% higher throughput than [DFlash2](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2/)**, and its gains extend to concurrent requests. At eight concurrent requests, throughput gains reach **27.3% for greedy decoding** and **17.1% for sampled decoding**, both on GSM8K.

![LAFA and DFlash2 throughput in tokens per second on GSM8K, MATH500, and HumanEval at concurrency 1, 2, 4, and 8. The six panels compare greedy and sampled decoding. LAFA has higher throughput in all 24 comparisons.](assets/lafa-throughput-concurrency.png)

*Each point is mean output throughput across four repetitions per model. Throughput is measured per GPU across all concurrent requests, including prefill time.*

LAFA proposes a block of 16 tokens in one flow step, and Qwen verifies the proposals. LAFA’s checkpoint contains 3.75B parameters, including a separate 1.27B-parameter token embedding; DFlash2’s contains 1.92B and reuses Qwen’s embedding. We use [SGLang’s native DFLASH candidate selection and verification paths](https://github.com/sgl-project/sglang/pull/56177) for both methods. We train on Open-PerfectBlend with AR data generated from Qwen3.8-27B with thinking disabled to simplify the setup.

We evaluate the complete test splits on one H200 GPU per server, using BF16 and tensor parallelism one. Thinking is disabled: greedy decoding uses T=0 and sampling uses T=1. Both methods use top-p 1, unrestricted target top-k, and a 2,048-token output cap. Draft proposals use argmax for greedy decoding and the same native conditional top-16 policy for sampling. These measurements compare the complete drafter designs, including their different parameter counts and block sizes. The [model card](https://huggingface.co/lafa-hf/Qwen3.8-27B-LAFA-b16-non-thinking) includes the complete result tables and installation instructions.

Acceptance length is substantially higher in **all 24 comparisons**. On greedy GSM8K at concurrency eight, it rises from **6.15 to 9.57 tokens per verification step**. Longer accepted blocks reduce the number of verification rounds needed to generate a response. LAFA is faster on every dataset at every tested concurrency. The relative gains generally narrow as concurrency rises.

![LAFA B16 and DFlash2 B8 acceptance length by dataset at eight concurrent requests. Greedy and sampled panels show higher acceptance length for LAFA on GSM8K, MATH500, and HumanEval.](assets/lafa-acceptance-datasets.png)

*Measured at eight concurrent requests. Acceptance length is output tokens per verification step, pooled across requests and four repetitions per model.*

Why one-step flow models (even without flow map distillation) already have such huge gains is still an open question for us. But the space is super exciting with many possibilities - flow map distillation to improve the acceptance further, curating a data mixture for training thinking mode drafters and creating sampling aware drafters. Language is going to flow in the future!
