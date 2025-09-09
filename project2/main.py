import streamlit as st
import PyPDF2
import io
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv() #load env variable from dotenv file

#configure the name of the tab(page) like you would in html
st.set_page_config(page_title="AI Resume Checker", page_icon="📄", layout="centered")

#streamlit will automatically render the writing and turn it into a page

st.title("Ai Resume Checker")
st.markdown("Upload your resume and get AI-powered feedback tailored to your needs!")


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Any time these values get a new value the whole python script gets ran with the variable storing whatever was entered

uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf","txt"])
job_role = st.text_input("Enter the job role you are targeting (optional)")

# button that will turn true when the button is pressed
analyze = st.button("Analyze Resume")

def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file) #loads in the pdf file
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text() + "\n" #each text on the page with a new line character at the end
    return text

def extract_text_from_file(uploaded_file):
    # the llm cant directly take the file so we take the text out of the pdf and read it and pass it to the llm
    if(uploaded_file.type == "application/pdf"):
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read())) #reading in the pdf file and converting it into a byte object which can be loaded into the pdf reader
    return uploaded_file.read().decode("utf-8") #standard text encoding

if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)

        if not file_content.strip(): #if no content in file stop the program
            st.error("File does not have content")
            st.stop()
        
        #pass the text into the llm and get the recommendations for the resume
        prompt = f"""Please analyze this resume and provide constructive feedback.
        Focus on the following aspects:
        1. Content clarity and impact
        2. Skills presentation
        3. Experience descriptions
        4. Specific improvements for {job_role if job_role else 'general job applications'}

        Resume content:
        {file_content}

        Please provide your analysis in a clear, structured format with specific recommentations."""

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert resume reviewer with years of experience in HR and recuritment."}, #this tells what llm should be doing
                {"role": "user", "content": prompt} #this is the content that will be given (the prompt that contains the file content and the job role)
            ],
            temperature=0.7,
            max_tokens=1000
        )
        st.markdown("### Analysis Results")
        st.markdown(response.choices[0].message.content) #take the first response from choices

    except Exception as e:
        st.error(f"An error occured: {str(e)}")
    

