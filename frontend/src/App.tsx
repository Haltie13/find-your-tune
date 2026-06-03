import { useState } from 'react';
import { SearchBar } from './components/SearchBar/SearchBar';
import { SongList } from './components/SongList/SongList';
import type { Song } from './types';

interface SearchPayload {
  query: string;
  file: File | null;
}

const API_BASE_URL = 'http://localhost:8000';
const AVAILABLE_GENRES = ['Pop', 'Rock', 'Rap/Hip Hop', 'Dance', 'Metal', 'Electro', 'R&B', 'Latino', 'Alternative'];

function App() {
  const [songs, setSongs] = useState<Song[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [playingTrackId, setPlayingTrackId] = useState<string | null>(null);
  const [limit, setLimit] = useState(5);
  const [selectedGenres, setSelectedGenres] = useState<string[]>([]);

  const handleSearch = async ({ query, file }: SearchPayload) => {
    setIsLoading(true);
    setError(null);
    setHasSearched(true);
    setPlayingTrackId(null);

    try {
      const formData = new FormData();
      if (file) {
        formData.append('file', file);
      }
      if (query) {
        formData.append('query', query);
      }

      let url = `${API_BASE_URL}/api/v1/search?limit=${limit}`;
      if (selectedGenres.length > 0) {
        selectedGenres.forEach((g) => {
          url += `&genres=${encodeURIComponent(g)}`;
        });
      }

      const response = await fetch(url, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Search failed');
      }

      const data = await response.json();
      setSongs(data);
    } catch (err: any) {
      setError(err.message || 'An error occurred');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTogglePlay = (trackId: string) => {
    setPlayingTrackId((prev) => (prev === trackId ? null : trackId));
  };

  const handleToggleGenre = (genre: string) => {
    setSelectedGenres((prev) =>
      prev.includes(genre) ? prev.filter((g) => g !== genre) : [...prev, genre]
    );
  };

  return (
    <div className="flex min-h-screen w-full flex-col overflow-hidden bg-[#131314] text-gray-100 font-sans">
      <main className="flex min-h-0 flex-1 flex-col overflow-y-auto p-4 pb-48">
        {!hasSearched ? (
          <div className="flex flex-1 flex-col items-center justify-center text-center">
            <h1 className="mb-4 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-4xl font-bold text-transparent md:text-5xl">
              Music Semantic Search
            </h1>
            <p className="max-w-md text-lg text-gray-400">
              Czego dzisiaj słuchamy? Opisz nastrój, wrzuć utwór, a my znajdziemy dla ciebie idealne utwory.
            </p>
          </div>
        ) : (
          <div className="mx-auto w-full max-w-2xl">
            {isLoading && (
              <div className="flex justify-center py-12">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-t-purple-500 border-gray-700"></div>
              </div>
            )}

            {error && (
              <div className="rounded-3xl border border-red-900 bg-red-950/20 p-5 text-center text-red-400">
                {error}
              </div>
            )}

            {!isLoading && !error && songs.length === 0 && (
              <div className="text-center text-gray-500 py-12">
                No songs found
              </div>
            )}

            {!isLoading && !error && songs.length > 0 && (
              <SongList
                songs={songs}
                playingTrackId={playingTrackId}
                onTogglePlay={handleTogglePlay}
              />
            )}
          </div>
        )}
      </main>

      <footer className="pointer-events-none fixed inset-x-0 bottom-0 z-20 px-4 pb-6 pt-4 bg-gradient-to-t from-[#131314] via-[#131314]/95 to-transparent">
        <div className="pointer-events-auto mx-auto w-full max-w-3xl space-y-4">
          <div className="bg-[#1e1e20]/60 backdrop-blur-lg border border-[#2b2b2f]/60 rounded-3xl p-4 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-xl shadow-black/10">
            <div className="flex flex-wrap gap-2 justify-center md:justify-start">
              {AVAILABLE_GENRES.map((genre) => {
                const isSelected = selectedGenres.includes(genre);
                return (
                  <button
                    key={genre}
                    type="button"
                    onClick={() => handleToggleGenre(genre)}
                    className={`rounded-full px-3.5 py-1 text-xs font-semibold border transition-all duration-200 active:scale-95 ${
                      isSelected
                        ? 'bg-purple-500/20 border-purple-500 text-purple-300 shadow-md shadow-purple-500/5'
                        : 'bg-[#1e1e20]/80 border-[#333] text-gray-400 hover:text-gray-200 hover:border-[#444]'
                    }`}
                  >
                    {genre}
                  </button>
                );
              })}
            </div>

            <div className="flex items-center justify-between md:justify-end gap-4 shrink-0 min-w-[200px]">
              <span className="text-xs font-medium text-gray-400">
                Limit: <span className="font-mono text-purple-400 font-bold">{limit} results</span>
              </span>
              <input
                type="range"
                min="1"
                max="50"
                value={limit}
                onChange={(e) => setLimit(Number(e.target.value))}
                className="h-1 w-24 cursor-pointer appearance-none rounded-lg bg-gray-700 accent-purple-500 focus:outline-none"
              />
            </div>
          </div>

          <SearchBar onSearch={handleSearch} />
        </div>
      </footer>
    </div>
  );
}

export default App;

