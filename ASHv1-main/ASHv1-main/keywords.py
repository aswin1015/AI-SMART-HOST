# from keybert import KeyBERT
# model=KeyBERT(model="distilbert-base-nli-mean-tokens")
# doc1="It is a great pleasure and honor for me to welcome all of you to this Conference on my first visit to this beautiful country. I would like to take this opportunity to thank the Government of Lebanon for so generously hosting and closely cooperating with our Regional Office for the Middle East, based here in Beirut. This marks the tenth year since the office was established, making it one of the longest-standing regional field presences of OHCHR, and we can only say that Lebanon’s reputation for hospitality is well-deserved. I very much look forward to my meetings with the government authorities and civil society representatives today and tomorrow.This regional conference on freedoms of expression, association and peaceful assembly is a very important initiative of the Regional Office, and has been prepared with the full support of OHCHR headquarters in Geneva. These are three fundamental rights without which most human rights cannot be fully enjoyed and properly protected, respected and fulfilled. As you will hear a little later, this conference is the culmination of a multi-year regional programme conducted by our office here, in excellent and fruitful collaboration with the International Labor Organization’s regional Office for Arab states. We hope to see this collaboration continue and for some significant steps forward to be taken in the protection of these rights. Fateh Azzam, head of our Regional Office, will tell you more about this programme shortly."
# print(model.extract_keywords(doc1,top_n=10,keyphrase_ngram_range=(1,3),stop_words="english"))

import nltk
# nltk.download('punkt_tab') 
# nltk.download('stopwords')
from rake_nltk import Rake
from project_llm import generate_response
from synthesizer import synthesize

# Initialize RAKE
def response_from_keywords(input_text):
    rake = Rake()
    file_path = 'generated_speeches/response.wav'
    # Input text
    text = input_text
    # Extract phrases
    rake.extract_keywords_from_text(text)
    keyphrases = rake.get_ranked_phrases_with_scores()

    response = ""
    numbers = min(5,len(keyphrases))
    for i in range(numbers):
        response += f"{keyphrases[i][1]}. "  # Add each key phrase with a period and space

    rense= generate_response(response)
    synthesize(rense,file_path)


