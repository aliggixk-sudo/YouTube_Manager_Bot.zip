import openai

OPENAI_API_KEY = "ضع_هنا_API_KEY"
openai.api_key = OPENAI_API_KEY

def generate_video_script(topic):
    prompt = f"اكتب سكريبت فيديو جذاب حول: {topic} بطريقة تجذب المشاهدين وتكون قصيرة"
    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role":"user","content":prompt}],
        temperature=0.7
    )
    script = response['choices'][0]['message']['content']
    return script

def generate_video_file(script, filename="temp_video.mp4"):
    # هنا يمكن دمج النص مع فيديوهات جاهزة أو صور
    with open(filename, "wb") as f:
        f.write(b"")  # مثال تجريبي
    return filename