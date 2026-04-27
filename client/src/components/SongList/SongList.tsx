import { Song } from "../Song/Song";
import type { Song as SongType } from '../../types'

const MOCK_SONGS: SongType[] = [
  {
    id: '1',
    title: 'Midnight City',
    artist: 'M83',
    genre: 'Synthpop',
    year: 2011,
    album: 'Hurry Up, We\'re Dreaming',
    description: 'An instrumental pop song with a classic synth sound.',
    tags: ['synthpop', 'electronic', 'dreamy', 'energetic'],
    key: 'F# major',
    bps: 120,
    instruments: ['synthesizer', 'drums', 'electric guitar', 'bass'],
    matchScore: 0.98
  },
  {
    id: '2',
    title: 'Starboy',
    artist: 'The Weeknd',
    genre: 'R&B',
    year: 2016,
    album: 'Starboy',
    description: 'A contemporary R&B song with electronic elements.',
    tags: ['rnb', 'pop', 'moody', 'chill'],
    key: 'C major',
    bps: 112,
    instruments: ['synthesizer', 'drums', 'vocals', 'piano'],
    matchScore: 0.85
  },
  {
    id: '3',
    title: 'Nightcall',
    artist: 'Kavinsky',
    genre: 'Synthwave',
    year: 2010,
    album: 'OutRun',
    description: 'A defining track of the synthwave genre.',
    tags: ['synthwave', 'drive', 'electronic', 'moody'],
    key: 'G minor',
    bps: 104,
    instruments: ['synthesizer', 'drums', 'vocals'],
    matchScore: 0.72
  },
    {
    id: '3',
    title: 'Nightcall',
    artist: 'Kavinsky',
    genre: 'Synthwave',
    year: 2010,
    album: 'OutRun',
    description: 'A defining track of the synthwave genre.',
    tags: ['synthwave', 'drive', 'electronic', 'moody'],
    key: 'G minor',
    bps: 104,
    instruments: ['synthesizer', 'drums', 'vocals'],
    matchScore: 0.72
  },
    {
    id: '3',
    title: 'Nightcall',
    artist: 'Kavinsky',
    genre: 'Synthwave',
    year: 2010,
    album: 'OutRun',
    description: 'A defining track of the synthwave genre.',
    tags: ['synthwave', 'drive', 'electronic', 'moody'],
    key: 'G minor',
    bps: 104,
    instruments: ['synthesizer', 'drums', 'vocals'],
    matchScore: 0.72
  },
    {
    id: '3',
    title: 'Nightcall',
    artist: 'Kavinsky',
    genre: 'Synthwave',
    year: 2010,
    album: 'OutRun',
    description: 'A defining track of the synthwave genre.',
    tags: ['synthwave', 'drive', 'electronic', 'moody'],
    key: 'G minor',
    bps: 104,
    instruments: ['synthesizer', 'drums', 'vocals'],
    matchScore: 0.72
  }
];

export const SongList = () => {
  return (
    <div className="mx-auto w-full max-w-2xl px-4 py-6">
      <div className="space-y-4">
        {MOCK_SONGS.map((song) => (
          <Song key={song.id} song={song} />
        ))}
      </div>
    </div>
  );
};