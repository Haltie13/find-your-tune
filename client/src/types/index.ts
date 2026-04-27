export interface Song {
    id: string;
    title: string;
    artist: string;
    genre: string;
    year: number;
    album: string;
    description: string;
    tags: string[];
    audioFragment?: any; // 10-30s fragment of audio
    key?: string; // e.g. C-major, A-minor
    bps?: number; // How fast is the track
    instruments?: string[];
    matchScore?: number; // how it is similar to our prompt
}