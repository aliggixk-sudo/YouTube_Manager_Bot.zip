import os
from datetime import datetime
from backend.ai_content import generate_video_script, generate_video_file
from backend.youtube_api import upload_video, get_audience_data
from backend.database import SessionLocal
from backend.models import Channel, Video

def publish_for_all_channels():
    db = SessionLocal()
    channels = db.query(Channel).filter(Channel.status=="active").all()
    for ch in channels:
        try:
            topic = select_topic_based_on_analytics(ch.channel_id)
            script = generate_video_script(topic)
            video_file = generate_video_file(script)
            video_id = upload_video(ch.api_key, video_file, f"فيديو: {topic}", script, [topic])
            analytics = get_audience_data(ch.api_key, ch.channel_id)
            save_video_record(db, ch.id, f"فيديو: {topic}", script, video_file, analytics)
            os.remove(video_file)
            print(f"✅ تم رفع الفيديو {video_id} وتحليل الجمهور للقناة {ch.channel_id}")
        except Exception as e:
            print(f"❌ خطأ في القناة {ch.channel_id}: {e}")
    db.close()

def save_video_record(db, channel_id, title, description, video_file, analytics):
    new_video = Video(
        channel_id=channel_id,
        title=title,
        description=description,
        video_file=video_file,
        publish_date=datetime.now(),
        analytics_data=str(analytics)
    )
    db.add(new_video)
    db.commit()

def select_topic_based_on_analytics(channel_id):
    # اختيار موضوع الفيديو بناءً على التحليلات السابقة
    popular_topics = ["تعلم التسويق", "تحفيز الذات", "تنمية مهارات"]
    return popular_topics[datetime.now().second % len(popular_topics)]