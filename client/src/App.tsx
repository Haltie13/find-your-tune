import { useState } from 'react';
import { SearchBar } from './components/SearchBar/SearchBar';
import { SongList } from './components/SongList/SongList';

interface SearchPayload {
  query: string;
  file: File | null;
}

function App() {
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = ({ query, file }: SearchPayload) => {
    console.log('Szukam:', { query, fileName: file?.name ?? null });
    // TODO: podłączyć request do backendu z query i plikiem MP3.
    // Na razie po prostu zmieniamy stan, żeby pokazać mockupy.
    setHasSearched(true);
  };

  return (
    <div className="flex min-h-screen w-full flex-col overflow-hidden bg-[#131314] text-gray-100 font-sans">
      <main className="flex min-h-0 flex-1 flex-col overflow-y-auto p-4 pb-32">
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
          <SongList />
        )}
      </main>

      <footer className="pointer-events-none fixed inset-x-0 bottom-0 z-20 px-4 pb-6 pt-4">
        <div className="pointer-events-auto mx-auto w-full max-w-3xl">
          <SearchBar onSearch={handleSearch} />
        </div>
      </footer>
    </div>
  );
}

export default App;
