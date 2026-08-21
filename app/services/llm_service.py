import asyncio
from functools import lru_cache

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
)

from app.core.config import settings
from app.core.logging import get_logger
from app.exceptions import (
    AIServiceError,
)


logger = get_logger(
    "app.ai.llm"
)


@lru_cache
def get_llm_components():

    logger.info(
        "loading_llm model=%s device=%s",
        settings.llm_model,
        settings.llm_device,
    )

    tokenizer = (
        AutoTokenizer.from_pretrained(
            settings.llm_model
        )
    )

    model = (
        AutoModelForCausalLM
        .from_pretrained(
            settings.llm_model,
            torch_dtype=torch.float32,
        )
    )

    model.to(
        settings.llm_device
    )

    model.eval()

    logger.info(
        "llm_loaded model=%s",
        settings.llm_model,
    )

    return tokenizer, model


def _generate_text(
    system_prompt: str,
    user_prompt: str,
) -> str:

    tokenizer, model = (
        get_llm_components()
    )

    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": user_prompt,
        },
    ]

    inputs = (
        tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        )
    )

    inputs = {
        name: tensor.to(
            model.device
        )
        for name, tensor
        in inputs.items()
    }

    input_length = (
        inputs["input_ids"].shape[-1]
    )

    with torch.inference_mode():

        outputs = model.generate(
            **inputs,
            max_new_tokens=(
                settings
                .llm_max_new_tokens
            ),
            do_sample=False,
            repetition_penalty=1.05,
            pad_token_id=(
                tokenizer.eos_token_id
            ),
        )

    generated_tokens = outputs[
        0,
        input_length:,
    ]

    answer = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True,
    )

    return answer.strip()


async def generate_text(
    system_prompt: str,
    user_prompt: str,
) -> str:

    try:

        return await asyncio.to_thread(
            _generate_text,
            system_prompt,
            user_prompt,
        )

    except Exception as error:

        logger.exception(
            "llm_generation_failed"
        )

        raise AIServiceError(
            (
                "The local language model "
                "could not generate "
                "a response."
            )
        ) from error