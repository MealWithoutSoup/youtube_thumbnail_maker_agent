import yt_dlp
'''유튜브 링크로부터 동영상을 다운받는다.'''
# youtube video url
url = "https://www.youtube.com/watch?v=fERehUJGNiQ"

ydl_opts = {
    # bestvideo+bestaudio: 최고 화질 영상 + 최고 음질 오디오를 ffmpeg로 병합
    "format": "bestvideo+bestaudio/best",
    "outtmpl": "./temp.%(ext)s",
    "merge_output_format": "mp4",
    # AAC 오디오 코덱으로 변환 (호환성 향상)
    "postprocessor_args": [
        "-c:v", "copy",      # 비디오는 재인코딩 하지 않음 (빠름)
        "-c:a", "aac",       # 오디오를 AAC 코덱으로 변환
        "-b:a", "192k",      # 오디오 비트레이트 192kbps
    ],
}

# 4. 들여쓰기(Indentation) 수정:
#    with 구문 내의 코드 블록은 반드시 들여쓰기 되어야 합니다.
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(url, download=True)
    title = info.get("title", "Unknown")
    print(f"{title} 다운로드 완료")