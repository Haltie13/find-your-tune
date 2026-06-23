export interface Song {
  track_id: string;
  title: string;
  artist: string;
  album?: string;
  preview_url?: string;
  cover_url?: string;
  genre?: string | string[];
  year?: number;
  bpm?: number;
  duration_sec?: number;
  similarity_score?: number;
}