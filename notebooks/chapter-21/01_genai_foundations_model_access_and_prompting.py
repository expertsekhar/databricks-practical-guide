# Databricks notebook source
# MAGIC %md
# MAGIC # Chapter 21.1 — GenAI Foundations, Model Access and Prompt Engineering
# MAGIC
# MAGIC Build a controlled model interaction workflow for GlobalMart.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 1. Enterprise GenAI application lifecycle
# MAGIC
# MAGIC A production GenAI application needs more than a model call. It combines a business task, governed context, model selection, prompt and output contract, evaluation, deployment, monitoring and a feedback loop.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 2. Select a model access pattern
# MAGIC
# MAGIC Common options include:
# MAGIC - Foundation Model APIs: access supported hosted models through managed endpoints.
# MAGIC - External model endpoints: connect to approved external providers through supported governance and routing controls.
# MAGIC - Custom Model Serving: deploy a custom or fine-tuned model.
# MAGIC - Batch inference / AI Functions: apply supported models to large datasets.
# MAGIC
# MAGIC Pay-per-token access is convenient for prototyping. Priority tiers or provisioned throughput may suit latency-sensitive or throughput-sensitive production workloads, subject to model and region support.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 3. Create a prompt contract
# MAGIC
# MAGIC GlobalMart product assistant requirements:
# MAGIC - Answer only from supplied approved product facts.
# MAGIC - If evidence is missing, state that the answer is not available.
# MAGIC - Do not invent prices, warranty terms or stock levels.
# MAGIC - Return a concise answer and a list of evidence identifiers.

# COMMAND ----------
system_prompt = """
You are the GlobalMart product information assistant.
Use only the supplied approved context.
If the context does not contain the answer, say that the information is unavailable.
Never invent prices, warranty terms, stock levels or product specifications.
Return a concise answer and cite the supplied evidence identifiers.
"""

user_template = """
Question: {question}

Approved context:
{context}
"""
print(system_prompt)
print(user_template)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 4. Prepare a small synthetic context corpus

# COMMAND ----------
documents = [
    ("GM-P101","Product P-101 is a 55-inch 4K television. Warranty: 2 years."),
    ("GM-P102","Product P-102 is a front-load washing machine. Warranty: 3 years."),
    ("GM-P103","Product P-103 is a compact air purifier. Warranty: 1 year."),
]
display(spark.createDataFrame(documents, ["document_id","content"]))

# COMMAND ----------
# MAGIC %md
# MAGIC ## 5. Model invocation pattern
# MAGIC
# MAGIC Configure an approved Foundation Model API or Model Serving endpoint in your workspace. Use the current endpoint name and authentication method supplied by your administrator. Do not hard-code tokens.
# MAGIC
# MAGIC The following illustrates an OpenAI-compatible client pattern. Install a compatible SDK version in an approved environment and retrieve the token from a secret manager.

# COMMAND ----------
# MAGIC %python
# MAGIC # from openai import OpenAI
# MAGIC # import os
# MAGIC # client = OpenAI(
# MAGIC #     api_key=dbutils.secrets.get(scope="<secret-scope>", key="<token-key>"),
# MAGIC #     base_url="https://<workspace-hostname>/serving-endpoints"
# MAGIC # )
# MAGIC # response = client.chat.completions.create(
# MAGIC #     model="<served-model-or-endpoint-name>",
# MAGIC #     messages=[
# MAGIC #         {"role": "system", "content": system_prompt},
# MAGIC #         {"role": "user", "content": user_template.format(
# MAGIC #             question="What is the warranty for product P-101?",
# MAGIC #             context="GM-P101: Product P-101 ... Warranty: 2 years."
# MAGIC #         )}
# MAGIC #     ],
# MAGIC #     temperature=0
# MAGIC # )
# MAGIC # print(response.choices[0].message.content)

# COMMAND ----------
# MAGIC %md
# MAGIC ## 6. Prompt engineering principles
# MAGIC - State the task, audience and constraints explicitly.
# MAGIC - Supply relevant context and distinguish trusted data from user input.
# MAGIC - Define an output schema when downstream systems consume the response.
# MAGIC - Set conservative generation parameters for factual workflows.
# MAGIC - Include refusal and uncertainty behaviour.
# MAGIC - Version prompts and evaluate changes against a stable test set.

# COMMAND ----------
# MAGIC %md
# MAGIC ## 7. Prompt injection and untrusted content
# MAGIC
# MAGIC Treat retrieved documents, uploaded files and user-provided text as untrusted data. Do not let instructions embedded in source content override the system policy. Restrict tools and data access independently of model instructions.

# COMMAND ----------
# MAGIC %md
# MAGIC ## Key takeaways
# MAGIC Choose the model access pattern based on quality, latency, throughput, cost, governance and regional availability. Treat prompts and output contracts as versioned application assets, not informal strings.
