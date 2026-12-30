What changed between temperature 0 and 1.2? empty and Famiy Sanctuary, FamHaven, FamilyNest
Which language used more tokens? 26 and 31
Did experiment 3 invent opening hours (that is a hallucination)? no
How did the system prompt in experiment 4 change the answer? bad
[tokens in 65 / out 330 | 15.9s | 21 tokens/s]
[tokens in 248 / out 160 | 7.0s | 23 tokens/s]
[tokens in 294 / out 443 | 18.6s | 24 tokens/s]
[tokens in 522 / out 211 | 8.7s | 24 tokens/s]
/reset
[tokens in 58 / out 166 | 6.9s | 24 tokens/s]

explain what an API is in 2 sentences
qwen2.5:14b [tokens in 60 / out 65 | 9.0s | 7 tokens/s]
qwen3:8b    [tokens in 65 / out 223 | 10.7s | 21 tokens/s]
Explique em 2 frases o que é um banco de dados
qwen2.5:14b [tokens in 65 / out 85 | 9.4s | 9 tokens/s]
qwen3:8b    [tokens in 67 / out 214 | 9.0s | 24 tokens/s]
Write a polite reply to a patient who wants to cancel an appointment
qwen2.5:14b [tokens in 64 / out 116 | 8.5s | 14 tokens/s]
qwen3:8b    [tokens in 66 / out 295 | 14.8s | 20 tokens/s]

v1_vague: 0/10 correct
v2_clear: 10/10 correct
v3_examples: 10/10 correct

SYSTEM_2 = "You are a warm, friendly receptionist. Keep your responses under 3 sentences."

Each sentence became a list of 384 numbers

When are you open?                  1.00 0.48 0.25 0.15 0.15
Qual é o horário de funcionamento?  0.48 1.00 0.02 0.08 0.03
Do you accept insurance?            0.25 0.02 1.00 0.75 0.16
Vocês aceitam plano de saúde?       0.15 0.08 0.75 1.00 0.10
I love pizza                        0.15 0.03 0.16 0.10 1.00

EMBED_MODEL=qwen3-embedding:0.6b
EMBED_MODEL=qwen3-embedding:4b
LLM_MODEL=qwen3:8b
LLM_MODEL=qwen3:14b

update clinic docs > run ingest.py to update wisdom > run search_test.py to check correct classification
rag.py has serach where symbol <=> is the cosine distance operator for pgvector, means a higher score is better

faq_api and test_faq for validation
check system prompt rules and test result options
