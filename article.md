# Making AR models Faster with Flows

In [Large Flow Language Models](https://arxiv.org/abs/2610.28559), we showed that a continuous flow model can draft multiple tokens in parallel and verify those drafts autoregressively within the same model. LAFA 7B reached **2.54× the throughput of an autoregressive baseline at same average accuracy** across IFEval, GSM8K, and HumanEval, measured on one H100 at batch size one.

Here, we extend flow drafting to a separate, larger target: **Qwen3.8-27B**. Our LAFA drafter delivers up to **38.5% higher throughput than DFlash2**[^dflash2], and its gains extend to concurrent requests. At eight concurrent requests, throughput gains reach **27.3% for greedy decoding** and **17.1% for sampled decoding**, both on GSM8K.

LAFA proposes a block of 16 tokens in one flow step, and Qwen verifies the proposals. We use SGLang’s native DFLASH candidate selection and verification paths for both methods. We train on Open-PerfectBlend with AR data generated from Qwen3.8-27B with thinking disabled to simplify the setup.

We evaluate the complete test splits on one H200 GPU per server, using BF16 and tensor parallelism one. Thinking is disabled: greedy decoding uses T=0 and sampling uses T=1. Both methods use top-p 1, unrestricted target top-k, and a 2,048-token output cap. Draft proposals use argmax for greedy decoding and the same native conditional top-16 policy for sampling. The [model card](https://huggingface.co/lafa-hf/Qwen3.8-27B-LAFA-b16-non-thinking) includes the complete result tables and installation instructions.

![LAFA and DFlash2 throughput in tokens per second on GSM8K, MATH500, and HumanEval at concurrency 1, 2, 4, and 8. The six panels compare greedy and sampled decoding. LAFA has higher throughput in all 24 comparisons.](assets/lafa-throughput-concurrency.png)

*Each point is mean output throughput across four repetitions per model. Throughput is measured per GPU across all concurrent requests, including prefill time.*

Acceptance length is substantially higher in **all 24 comparisons**. On greedy GSM8K at concurrency eight, it rises from **6.15 to 9.57 tokens per verification step**. Longer accepted blocks reduce the number of verification rounds needed to generate a response. LAFA is faster on every dataset at every tested concurrency. The relative gains generally narrow as concurrency rises.

Why 1-step flow models (without flow map distillation) have such huge gains is still an open question for us. But the space is super exciting with many possibilities - flow map distillation to improve the acceptance further, curating a data mixture for training thinking mode drafters and creating sampling aware drafters. Language is going to flow in the future!

[^dflash2]: DFlash2 baseline: [SGLang code at `52dd391`](https://github.com/sgl-project/sglang/tree/52dd39189390e7ec1ea0cef229a1eac27e11fe31) and [Qwen3.8-27B-DFlash2 B8 checkpoint at `50307d4`](https://huggingface.co/z-lab/Qwen3.8-27B-DFlash2/tree/50307d4c4cde6860d4eee73e2547cd786fe8e8a4).
