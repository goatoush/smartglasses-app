import os
from openai import OpenAI

client = OpenAI(
    api_key = "XXX",
)

response = client.chat.completions.create(
   model = "gpt-3.5-turbo-0125",
   messages = [
       {
           "role": "user",
           "content": "Translate the following to french: The window is on the right side of the room, next to the bed"
       }
   ],
   max_tokens = 300,
)

# response = client.chat.completions.create(
#     model = "gpt-4o",
#     messages = [
#         {
#             "role": "user",
#             "content": [
#                 {
#                     "type":  "text",
#                 }
#             ]
#         }
#     ],
#     max_tokens = 300,
# )


print(response.choices[0].message.content)
