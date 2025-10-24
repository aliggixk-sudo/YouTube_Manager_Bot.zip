from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def upload_video(api_key, video_file, title, description, tags):
    youtube = build('youtube', 'v3', developerKey=api_key)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title, "description": description, "tags": tags},
            "status": {"privacyStatus": "public"}
        },
        media_body=MediaFileUpload(video_file)
    )
    response = request.execute()
    return response["id"]

def get_audience_data(api_key, channel_id):
    youtube = build('youtube', 'v3', developerKey=api_key)
    analytics = youtube.analytics().reports().query(
        ids=f"channel=={channel_id}",
        startDate="2025-01-01",
        endDate="2025-12-31",
        metrics="views,likes,comments",
        dimensions="video"
    ).execute()
    return analytics