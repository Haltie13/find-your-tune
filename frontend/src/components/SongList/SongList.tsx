import { Song } from '../Song/Song';
import type { Song as SongType } from '../../types';

interface SongListProps {
  songs: SongType[];
  playingTrackId: string | null;
  onTogglePlay: (trackId: string) => void;
}

export const SongList = ({ songs, playingTrackId, onTogglePlay }: SongListProps) => {
  return (
    <div className="mx-auto w-full max-w-2xl px-4 py-6">
      <div className="space-y-4">
        {songs.map((song) => (
          <Song
            key={song.track_id}
            song={song}
            isPlaying={playingTrackId === song.track_id}
            onTogglePlay={onTogglePlay}
          />
        ))}
      </div>
    </div>
  );
};