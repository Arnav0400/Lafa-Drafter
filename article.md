# Making AR models Faster with Flows

In [Large Flow Language Models](https://arxiv.org/abs/2610.28559), we showed that a continuous flow model can draft multiple tokens in parallel and verify those drafts autoregressively within the same model. LAFA 7B reached **2.54× the throughput of an autoregressive baseline at same average accuracy** across IFEval, GSM8K, and HumanEval, measured on one H100 at batch size one.

Here, we extend flow drafting to a separate, larger target: **Qwen3.8-27B**. Our LAFA drafter delivers up to **38.5% higher throughput than public DFlash2**, and its gains extend to concurrent requests. At eight concurrent requests, throughput gains reach **27.3% for greedy decoding** and **17.1% for sampled decoding**, both on GSM8K.

LAFA proposes a block of 16 tokens in one flow step, and Qwen verifies the proposals. We use SGLang’s native DFLASH candidate selection and verification paths for both methods. We train on Open-PerfectBlend with AR data generated from Qwen3.8-27B with thinking disabled to simplify the setup.

We evaluate on GSM8K, MATH500, HumanEval, and MBPP test splits at concurrency 1, 2, 4, and 8. Every server uses one H200 GPU with BF16 and tensor parallelism one. We test **T=0 and T=1 with thinking disabled**; T=1 is sampled, non-thinking generation. Both methods use top-p 1, unrestricted target top-k, and a 2,048-token output cap. Draft proposals use argmax at T=0 and the same native conditional top-16 policy at T=1. The [model card](https://huggingface.co/lafa-hf/Qwen3.8-27B-LAFA-b16-non-thinking) includes the complete result tables and installation instructions.

![LAFA throughput gain over public DFlash2 at concurrency 1, 2, 4, and 8. Gains remain positive across all greedy settings and all sampled settings except MBPP at concurrency 4 and 8.](assets/lafa-throughput-concurrency.png)

*Each point compares mean throughput across four repetitions per model. 0% marks DFlash2 throughput.*

Acceptance length is substantially higher in **all 32 comparisons**. On greedy GSM8K at concurrency eight, it rises from **6.15 to 9.57 tokens per verification step**. Longer accepted blocks reduce the number of verification rounds needed to generate a response. With greedy decoding, it is faster on every dataset at every tested concurrency. At concurrency eight, the gains are **27.3% on GSM8K, 17.6% on MATH500, 21.6% on HumanEval, and 7.3% on MBPP**. The sampled results show the same broad pattern. At concurrency eight, LAFA is **17.1% faster on GSM8K, 8.0% on MATH500, and 12.1% on HumanEval**. MBPP is the exception: throughput is 1.5% lower at concurrency four and 2.1% lower at concurrency eight. The relative gains generally narrow as concurrency rises, while remaining positive in most settings.

Why 1-step flow models (without flow map distillation) have such huge gains is still an open question for us. But the space is super exciting with many possibilities - flow map distillation to improve the acceptance further, curating a data mixture for training thinking mode drafters and creating sampling aware drafters. Language is going to flow in the future!
