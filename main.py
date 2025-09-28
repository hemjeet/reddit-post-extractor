import streamlit as st
import requests
import json
from openai import OpenAI
st.set_page_config(page_title="Reddit Post Extractor", layout="wide")


st.title("📥 Reddit Post Extractor")

def generate_context(prompt):
    '''Takes prompt to genreate context for the chunks'''
    client = OpenAI(api_key = "sk-4f7288a6c1a444edb9ea8f94ecb9e044", base_url = "https://api.deepseek.com")
    response = client.chat.completions.create(
        model = "deepseek-chat",
        
        messages = [
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": prompt}, 
        ],
        
        stream = True
    )
    for i in response:
        yield i.choices[0].delta.content

# Input box for Reddit .json URL
json_url = st.text_input("Enter Reddit JSON link (thread URL with .json at the end):")
if st.button('submit'):

    if json_url:
        try:
            headers = {"User-Agent": "reddit-extractor-app"}
            data = requests.get(json_url, headers=headers).json()

            # Get OP’s post data
            post = data[0]["data"]["children"][0]["data"]

            # Extract details
            post_details = {
                "title": post.get("title", ""),
                "author": post.get("author", ""),
                "content": post.get("selftext", ""),
                "score": post.get("score", 0),
                "subreddit": post.get("subreddit", ""),
                "created_utc": post.get("created_utc", ""),
                "url": "https://reddit.com" + post.get("permalink", "")
            }
            content = post_details.get('content', '')

            prompt = f"""
                Given the \n
                {content} \nsummarize each and every point of the author. Dont skip anything.
                Make sure you capture all the details
            """
            st.write_stream(generate_context(prompt))



        except Exception as e:
            st.error(f"Error fetching post: {e}")
