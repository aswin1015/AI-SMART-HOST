from huggingface_hub import InferenceClient
from langchain.prompts import PromptTemplate
import os
# from langchain.chains import SequentialChain
# from langchain.chains import LLMChain
# from langchain_community.llms import HuggingFaceEndpoint



repo_id = 'mistralai/Mistral-7B-Instruct-v0.2'
HF_TOKEN = os.getenv('HF_TOKEN')


# llm = HuggingFaceEndpoint(
#     repo_id=repo_id,  temperature=0.1, model_kwargs={"token": os.getenv('HF_TOKEN'), "max_length":128}
# )
client = InferenceClient(model=repo_id, token=HF_TOKEN)
def query_llm(prompt):
    response = client.text_generation(prompt,max_new_tokens=128,temperature=.1)
    return response

def speaker_intro(name,role_of_speaker,achievements,description):
    prompt_template_name = PromptTemplate(
    input_variables= ['name','role_of speaker','achievements','description'],
    template = """
You are an expert event compere, skilled at delivering diverse and engaging stage introductions. Craft a compelling, single-paragraph introduction (40 words max) based on the inputs below.
You don't have to include multiple approaches, just have to give a single paragraph.

Vary the introduction style using one of the following approaches:

A thought-provoking question related to the speaker’s expertise.
A quote or anecdote that connects with their role.
A suspenseful buildup before revealing their name.
A direct, high-energy introduction for enthusiasm.
Instructions:

Do not begin with "Ladies and Gentlemen."
Ensure the introduction flows naturally as a seamless paragraph.
Maintain a strong, engaging tone relevant to the event.
Avoid emojis.
Inputs:

Event Description: {description}
Name of Speaker: {name}
Role of the Speaker: {role_of_speaker}
Notable Achievements: {achievements}
Generate a unique and impactful script each time.

The Event is not about the Speaker.


    """
    )
    

    # llm_chain= LLMChain(prompt=prompt_template_name, llm=llm)
    # response= llm_chain.run({'name':name,'role_of_speaker':role_of_speaker,'achievements':achievements,'description': description})
    prompt_text = prompt_template_name.format(name=name,role_of_speaker=role_of_speaker,achievements=achievements,description=description)
    response = query_llm(prompt_text)
    return response


def generate_response(response_input):
    prompt_template = PromptTemplate(
        input_variables=['response'],
        template="""
        You are an expert scriptwriter. The speaker has delivered a talk, and you are tasked with creating a closing statement. Your job is to thank the speaker for their insights and acknowledge the main points they made.

        The speaker mentioned the following points:
        {response}

        Please craft a warm and sincere thank you message that:
        1. Don't need to acknowldge the audience
        2. Acknowledges the speaker's contribution.
        3. Highlights the key points of the speech.
        4. Ends with a thoughtful thank you and appreciation.
        5. Must generate a single paragraph with less than 50 words
        6. You don't have to 
         a)Here are your key phrases in sentence form:
         b)Here's my attempt:

        Your response should not restate the exact words the speaker used but summarize their ideas and conclude with a formal thank you note.
        """
    )
    
    # Set up the LLMChain
    # llm_chain = LLMChain(prompt=prompt_template, llm=llm)
    
    # Run the LLMChain to generate a response
    # response_output = llm_chain.run({'response': response_input})
    prompt_text = prompt_template.format(response=response_input)
    response_output = query_llm(prompt_text)
    return response_output

def description_llm(des):
    prompt_template = PromptTemplate(
        input_variables=['des'],
        template="""
        You are an expert scriptwriter. The event coordinators have given a description of the event that going to take place.You must create a introduction to the event welcoming everyone present at the event.

        The user mentioned the following points:
        {des}

        Please craft a warm and sincere thank you message that:
        1. Highlights the key points of the event.
        2. Ends with a thoughtful thank you and appreciation.
        3. Must generate a single paragraph with less than 100 words.
        4. You don't have to 
         a)Here are your key phrases in sentence form:
         b)Here's my attempt:

        Your response should not halucinate anything other that the description given by the user.
        """
    )

    # llm_chain = LLMChain(prompt=prompt_template, llm=llm)
    
    # Run the LLMChain to generate a response
    # desp = llm_chain.run({'des': des})
    prompt_text = prompt_template.format(des=des)
    desp = query_llm(prompt_text)

    return desp

def conclusion_llm(des):
    prompt_template = PromptTemplate(
        input_variables=['des'],
        template="""
        You are an expert scriptwriter. The event coordinators have given a description of the event that going to take place.You must create a conclusion to the event thanking everyone present at the event.

        The user mentioned the following points:
        {des}

        Please craft a warm and sincere thank you message that:
        1. Highlights the key points of the event.
        2. Ends with a thoughtful thank you and appreciation.
        3. Must generate a single paragraph with less than 100 words.
        4. You don't have to 
         a)Here are your key phrases in sentence form:
         b)Here's my attempt:

        Your response should not halucinate anything other that the description given by the user.
        """
    )

    # llm_chain = LLMChain(prompt=prompt_template, llm=llm)
    
    # Run the LLMChain to generate a response
    # concl_resp = llm_chain.run({'des': des})
    prompt_text = prompt_template.format(des=des)
    concl_resp = query_llm(prompt_text)
    return concl_resp


print(conclusion_llm("The event is about the global warming and its effects on the environment."))