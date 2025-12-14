import os
from googleapiclient.discovery import build
from datetime import datetime, timedelta

class YouTubeVideoFinder:
    def __init__(self, api_key):
        self.youtube = build('youtube', 'v3', developerKey=api_key)
    
    def search_trending_videos(self, 
                              query="podcast highlights", 
                              max_results=10,
                              min_views=100000,
                              duration_range="medium",  # short (< 4min), medium (4-20min), long (> 20min)
                              days_old=7):
        """
        Search for trending videos that are good candidates for viral shorts
        
        Args:
            query: Search term (e.g., "podcast", "funny moments", "highlights")
            max_results: Number of videos to return
            min_views: Minimum view count
            duration_range: Video length filter
            days_old: How recent (videos from last N days)
        """
        
        # Calculate date filter
        published_after = (datetime.now() - timedelta(days=days_old)).isoformat() + 'Z'
        
        # Search for videos
        search_response = self.youtube.search().list(
            q=query,
            part='id,snippet',
            type='video',
            maxResults=max_results * 2,  # Get more to filter
            order='viewCount',
            publishedAfter=published_after,
            videoDuration=duration_range,
            relevanceLanguage='en'
        ).execute()
        
        video_ids = [item['id']['videoId'] for item in search_response['items']]
        
        # Get detailed stats
        videos_response = self.youtube.videos().list(
            part='snippet,statistics,contentDetails',
            id=','.join(video_ids)
        ).execute()
        
        # Filter and format results
        candidates = []
        for video in videos_response['items']:
            stats = video['statistics']
            views = int(stats.get('viewCount', 0))
            
            if views < min_views:
                continue
            
            candidates.append({
                'video_id': video['id'],
                'url': f"https://www.youtube.com/watch?v={video['id']}",
                'title': video['snippet']['title'],
                'channel': video['snippet']['channelTitle'],
                'views': views,
                'likes': int(stats.get('likeCount', 0)),
                'comments': int(stats.get('commentCount', 0)),
                'duration': video['contentDetails']['duration'],
                'published': video['snippet']['publishedAt']
            })
        
        # Sort by engagement (views + likes + comments)
        candidates.sort(key=lambda x: x['views'] + x['likes']*10 + x['comments']*5, reverse=True)
        
        return candidates[:max_results]
    
    def find_best_video(self, categories=None):
        """
        Automatically find the best video across multiple categories
        
        Args:
            categories: List of search queries, defaults to viral-friendly topics
        """
        if categories is None:
            categories = [
                "podcast funny moments",
                "comedy highlights",
                "gaming highlights",
                "reaction compilation",
                "podcast clips"
            ]
        
        all_candidates = []
        
        for category in categories:
            print(f"Searching: {category}...")
            results = self.search_trending_videos(query=category, max_results=3)
            all_candidates.extend(results)
        
        # Remove duplicates and sort
        seen = set()
        unique_candidates = []
        for video in all_candidates:
            if video['video_id'] not in seen:
                seen.add(video['video_id'])
                unique_candidates.append(video)
        
        unique_candidates.sort(key=lambda x: x['views'] + x['likes']*10 + x['comments']*5, reverse=True)
        
        return unique_candidates[:10]
    
    def display_results(self, videos):
        """Pretty print video search results"""
        print("\n" + "="*80)
        print("TRENDING VIDEO CANDIDATES")
        print("="*80)
        
        for i, video in enumerate(videos, 1):
            print(f"\n{i}. {video['title']}")
            print(f"   Channel: {video['channel']}")
            print(f"   Views: {video['views']:,} | Likes: {video['likes']:,} | Comments: {video['comments']:,}")
            print(f"   URL: {video['url']}")
        
        print("\n" + "="*80)