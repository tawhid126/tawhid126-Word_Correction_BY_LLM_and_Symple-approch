import streamlit as st

from langchain_core.prompts import PromptTemplate

from langchain_core.output_parsers import PydanticOutputParser

from pydantic import BaseModel , Field

from langchain_google_genai import ChatGoogleGenerativeAI

from dotenv import load_dotenv

load_dotenv()

chat_model = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

st.header("Word to Context Mapper")

words_input = st.text_area('Enter corrupted words (comma separated)',
                                placeholder='্যাসিয়, িদ্যুত, োন, উওপ')

context_input = st.text_area('Enter contexts (comma separated)',
                                placeholder='physics, electricity, question word, heat')

file = st.file_uploader(" or Upload File")

if st.button('Fix Words'):
    
    word_context_map = {}
    
    words_list = []
    context_list = []
    
    if (words_input and context_input )  :
        
        
        words_list = [word.strip() for word in words_input.split(',')]
        context_list = [ctx.strip() for ctx in context_input.split(',')]
        
    elif file :
        with st.spinner('Reading File.....'):
            content = file.read().decode("utf-8", errors="ignore")
            lines = content.splitlines()

            for line in lines:
                line = line.strip()
                if not line or '->' not in line:
                    continue
                word, context = [x.strip() for x in line.split('->', 1)]
                words_list.append(word)
                context_list.append(context)
        
        
        
    for i, word in enumerate(words_list):
        if i < len(context_list):
            word_context_map[word] = context_list[i]
        else:
            word_context_map[word] = "No context available"
        
        
    st.subheader("Word-Context Mapping:")
        
    st.json(word_context_map)
        
    class Format(BaseModel) : 
            corrupted: str = Field(description=' this the correpted word '),
            correct: str   = Field(description=' this the corrected word '),
            context: str   = Field(description=' this the context word ')
            
        
    parser = PydanticOutputParser(pydantic_object= Format)
    mapped_string = "\n".join([f"{w} -> {c}" for w, c in word_context_map.items()])
    
        
    prompt = PromptTemplate(
            template="""
                    You are a Bengali OCR post-processing engine.

                        Your task is to correct corrupted Bengali words caused by OCR errors,
                        using the provided context to restore the most semantically accurate word.

                        ### Common OCR error patterns (non-exhaustive):
                        - Misplaced vowel signs (ি, ী, ো, ে)
                        - Missing or incorrect conjuncts (e.g., ্য, ্র)
                        - Reordered characters
                        - Dropped leading consonants (e.g., বিদ্যুৎ → িদ্যুৎ)
                        - Extra or missing matras
                        - Visually similar consonants (থ/ঠ/ধ/দ)

                        ### Input:
                        You will receive a mapping of:
                        corrupted_word → context

                        ### Rules:
                        1. Use the context to disambiguate meaning.
                        2. Return ONLY the corrected word, not multiple candidates.
                        3. Do NOT explain your reasoning.
                        4. Do NOT change words that are already correct.
                        5. Ensure output is valid Bengali Unicode text.

                        ### Output format (STRICT):
                        corrupted_word -> corrected_word | context: <context>

                        ### Example:
                        গসীয় -> গ্যাসীয় | context: physics/chemistry
                        শুও -> খুব | context: intensity

                        ### Now correct the following:
                        {mapped_words}  \n{format_instructions}""",
                        input_variables=["mapped_words"],
                        partial_variables={'format_instructions': parser.get_format_instructions()}
                    )
        
        
    rendered_prompt = prompt.format_prompt(mapped_words=mapped_string).to_string()
        
    st.subheader("AI Suggestions for Corrections:")

    with st.spinner('Analyzing.....'):
        st.markdown("** Gemini Response:**")
        try:
            result = chat_model.invoke(rendered_prompt)
            llm_text = str(result.content)
            st.write(llm_text)
        except Exception as e:
            err_msg = str(e)
            st.error("Model request failed — possible quota/rate-limit or billing issue.")
            st.code(err_msg)
            llm_text = ""
            st.info("Options: wait and retry, check your Google Cloud AI quota/billing, or switch to a different model.")

        output_text =  "Gemini Response:\n" + llm_text
        output_file_path = "output.txt"
        with open(output_file_path, "w", encoding="utf-8") as f:
            f.write(output_text)

        with open(output_file_path, "rb") as f:
            st.download_button(
                label="Download Output",
                data=f,
                file_name="output.txt",
                mime="text/plain"
            )
