import os
import streamlit as st
import requests
import json
from openai import OpenAI

st.set_page_config(page_title="Reddit Post Extractor", layout="wide")
st.title("📥 Reddit Post Extractor")

def generate_context(prompt, api_key):
    '''Takes prompt to generate context for the chunks'''
    try:
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "You are a helpful assistant that provides comprehensive summaries."},
                {"role": "user", "content": prompt}, 
            ],
            stream=True
        )
        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    except Exception as e:
        yield f"Error generating analysis: {str(e)}"

# Inputs
api_key = st.text_input("Enter your DeepSeek API key:", type="password")
json_url = st.text_input("Enter Reddit JSON link (thread URL with .json at the end):")

if st.button('Analyze Post'):
    if not api_key:
        st.error("Please enter your API key")
        st.stop()
        
    if not json_url:
        st.error("Please enter a Reddit JSON URL")
        st.stop()

    try:
        with st.spinner('Fetching Reddit data...'):
            headers = {"User-Agent": "reddit-extractor-app/1.0"}
            response = requests.get(json_url, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()

        # Get OP's post data
        post = data[0]["data"]["children"][0]["data"]
        
        # Extract details
        post_details = {
            "title": post.get("title", "No Title"),
            "author": post.get("author", "[deleted]"),
            "content": post.get("selftext", ""),
            "score": post.get("score", 0),
            "subreddit": post.get("subreddit", ""),
            "created_utc": post.get("created_utc", ""),
            "url": "https://reddit.com" + post.get("permalink", "")
        }
        
        content = post_details['content']
        
        # Display post info
        st.subheader("📋 Post Details")
        col1, col2 = st.columns(2)
        with col1:
            st.write(f"**Title:** {post_details['title']}")
            st.write(f"**Author:** u/{post_details['author']}")
            st.write(f"**Subreddit:** r/{post_details['subreddit']}")
        with col2:
            st.write(f"**Score:** {post_details['score']}")
            st.write(f"**Content Length:** {len(content)} characters")
        
        st.divider()
        
        # Check content
        if not content or content == "[removed]" or content == "[deleted]":
            st.warning("This post has no content to analyze (may be removed, deleted, or link-only).")
            st.stop()
            
        if len(content) < 30:
            st.warning("Post content is very short. Analysis may be limited.")

        # Generate analysis
        st.subheader("📊 Analysis")
        
        prompt = f"""
                    Analyze this Reddit post content and provide a comprehensive summary:

                    TITLE: {post_details['title']}
                    CONTENT:
                    {content}

                    Please extract and organize ALL key information as follows:

                    1. **Main Thesis/Core Message** - The primary point the author is making
                    2. **Key Arguments/Points** - Every significant claim or argument made  
                    3. **Supporting Evidence** - Data, examples, or reasoning provided
                    4. **Conclusions/Recommendations** - Any final thoughts or calls to action
                    5. **Notable Details** - Important specifics, numbers, or unique insights

                    Ensure no substantive points are omitted from the original content.
                """
        with st.spinner('Analyzing content...'):
            st.write_stream(generate_context(prompt, api_key))

    except Exception as e:
        st.error(f"Error: {str(e)}")