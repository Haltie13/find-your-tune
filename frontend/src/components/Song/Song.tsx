import { useState, useRef, useEffect } from 'react';
import type { Song as SongType } from '../../types';

interface SongProps {
  song: SongType;
  isPlaying: boolean;
  onTogglePlay: (trackId: string) => void;
}

const API_BASE_URL = 'http://localhost:8000';

export const Song = ({ song, isPlaying, onTogglePlay }: SongProps) => {
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);

  useEffect(() => {
    if (!audioRef.current) return;
    if (isPlaying) {
      audioRef.current.play().catch(() => {});
    } else {
      audioRef.current.pause();
    }
  }, [isPlaying]);

  const handleTimeUpdate = () => {
    if (audioRef.current) {
      setCurrentTime(audioRef.current.currentTime);
    }
  };

  const handleLoadedMetadata = () => {
    if (audioRef.current) {
      setDuration(audioRef.current.duration);
    }
  };

  const handleAudioEnded = () => {
    onTogglePlay(song.track_id);
    setCurrentTime(0);
  };

  const handleMouseEnter = (e: React.MouseEvent<HTMLDivElement>) => {
    const container = e.currentTarget;
    const text = container.querySelector('.scroll-text') as HTMLElement;
    if (text) {
      const diff = text.scrollWidth - container.clientWidth;
      if (diff > 0) {
        text.style.transform = `translateX(-${diff + 8}px)`;
        text.style.transition = `transform ${Math.max(1.5, diff / 40)}s linear`;
      }
    }
  };

  const handleMouseLeave = (e: React.MouseEvent<HTMLDivElement>) => {
    const container = e.currentTarget;
    const text = container.querySelector('.scroll-text') as HTMLElement;
    if (text) {
      text.style.transform = 'translateX(0)';
      text.style.transition = 'transform 0.5s ease-out';
    }
  };

  const progressPercent = duration > 0 ? (currentTime / duration) * 100 : 0;
  const matchPercent = song.similarity_score ? Math.round(song.similarity_score * 100) : null;
  const showBpm = typeof song.bpm === 'number' && song.bpm > 0;
  const genresList = Array.isArray(song.genre) ? song.genre : song.genre ? [song.genre] : [];

  return (
    <div className="w-full rounded-3xl border border-[#2b2b2f]/80 bg-[#1e1e20]/60 p-5 backdrop-blur-md transition-all duration-300 hover:border-[#3f3f46]/80 hover:bg-[#27272a]/50 hover:shadow-lg hover:shadow-purple-500/5">
      <audio
        ref={audioRef}
        src={song.preview_url ? `${API_BASE_URL}${song.preview_url}` : undefined}
        onTimeUpdate={handleTimeUpdate}
        onLoadedMetadata={handleLoadedMetadata}
        onEnded={handleAudioEnded}
      />

      <div className="flex flex-col gap-4 sm:flex-row sm:items-center">
        <div className="relative h-20 w-20 shrink-0 self-center overflow-hidden rounded-2xl bg-[#2d2d30] shadow-md group">
          {song.cover_url ? (
            <img
              src={`${API_BASE_URL}${song.cover_url}`}
              alt={song.title}
              className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-105"
            />
          ) : (
            <div className="flex h-full w-full items-center justify-center bg-gradient-to-br from-purple-500/20 to-blue-500/20 text-gray-400">
              <svg className="h-8 w-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
              </svg>
            </div>
          )}

          <button
            onClick={() => onTogglePlay(song.track_id)}
            className={`absolute inset-0 flex items-center justify-center bg-black/40 transition-all duration-300 focus:outline-none ${
              isPlaying ? 'opacity-100 bg-black/50' : 'opacity-0 group-hover:opacity-100 hover:bg-black/50'
            }`}
          >
            <div className="relative flex items-center justify-center h-12 w-12">
              <svg className="absolute h-full w-full transform -rotate-90" viewBox="0 0 48 48">
                <circle
                  cx="24"
                  cy="24"
                  r="20"
                  className="stroke-white/10 fill-none"
                  strokeWidth="3"
                />
                <circle
                  cx="24"
                  cy="24"
                  r="20"
                  className="stroke-purple-500 fill-none transition-all duration-200 ease-out"
                  strokeWidth="3"
                  strokeDasharray="125.66"
                  strokeDashoffset={125.66 - (125.66 * progressPercent) / 100}
                  strokeLinecap="round"
                />
              </svg>
              {isPlaying ? (
                <svg className="relative h-5 w-5 text-white fill-current z-10" viewBox="0 0 24 24">
                  <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z" />
                </svg>
              ) : (
                <svg className="relative h-5 w-5 text-white fill-current z-10 translate-x-[1px]" viewBox="0 0 24 24">
                  <path d="M8 5v14l11-7z" />
                </svg>
              )}
            </div>
          </button>
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-4 w-full min-w-0">
            <div className="flex-1 min-w-0">
              <div
                onMouseEnter={handleMouseEnter}
                onMouseLeave={handleMouseLeave}
                className="w-full overflow-hidden whitespace-nowrap"
              >
                <h3 className="scroll-text inline-block text-lg font-bold text-white transition-colors hover:text-purple-400">
                  {song.title}
                </h3>
              </div>
              <div
                onMouseEnter={handleMouseEnter}
                onMouseLeave={handleMouseLeave}
                className="w-full overflow-hidden whitespace-nowrap mt-0.5"
              >
                <p className="scroll-text inline-block text-sm text-gray-400">
                  {song.artist} • <span className="text-gray-500">{song.album}</span>
                </p>
              </div>
            </div>

            <div className="shrink-0 flex items-center">
              {matchPercent !== null && (
                <span className="rounded-full bg-gradient-to-r from-purple-500/10 to-blue-500/10 border border-purple-500/20 px-3 py-1 text-xs font-semibold text-purple-300 shadow-sm whitespace-nowrap">
                  {matchPercent}% match
                </span>
              )}
            </div>
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-2">
            {song.year && (
              <span className="rounded-md bg-[#252528] px-2 py-0.5 text-xs text-gray-400">
                {song.year}
              </span>
            )}

            {showBpm && (
              <span className="rounded-md bg-[#252528] px-2 py-0.5 text-xs text-purple-400 font-mono">
                {Math.round(song.bpm!)} BPM
              </span>
            )}

            {genresList.map((g, idx) => (
              <span key={idx} className="rounded-md bg-blue-500/10 border border-blue-500/10 px-2 py-0.5 text-xs text-blue-400">
                {g}
              </span>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};