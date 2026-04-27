import { useState, type ChangeEvent, type FormEvent } from 'react';

interface SearchPayload {
  query: string;
  file: File | null;
}

interface SearchBarProps {
  onSearch: (payload: SearchPayload) => void;
}

export const SearchBar = ({ onSearch }: SearchBarProps) => {
  const [query, setQuery] = useState('');
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleSubmit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    const normalizedQuery = query.trim();
    if (!normalizedQuery && !selectedFile) {
      return;
    }

    onSearch({
      query: normalizedQuery,
      file: selectedFile,
    });
  };

  const handleFileChange = (e: ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0] ?? null;

    if (file && file.type !== 'audio/mpeg' && !file.name.toLowerCase().endsWith('.mp3')) {
      setSelectedFile(null);
      e.target.value = '';
      return;
    }

    setSelectedFile(file);

    // TODO: po podłączeniu backendu wysłać wybrany plik MP3 razem z zapytaniem.
  };

  return (
    <form onSubmit={handleSubmit} className="w-full space-y-2">
      <div className="relative w-full">
        <input
          type="text"
          value={query}
          onChange={(e: ChangeEvent<HTMLInputElement>) => setQuery(e.target.value)}
          placeholder="Opisz vibe, nastrój, gatunek..."
          className="w-full rounded-full border border-[#333] bg-[#1e1e20] py-4 pl-14 pr-14 text-gray-100 transition-colors placeholder:text-gray-500 focus:border-[#555] focus:outline-none"
        />

        <label className="absolute left-2 top-1/2 -translate-y-1/2 cursor-pointer rounded-full bg-[#333] p-2.5 text-white transition-colors hover:bg-[#444]">
          <input
            type="file"
            accept="audio/mpeg,.mp3"
            onChange={handleFileChange}
            className="hidden"
          />
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M9 19l3 3m0 0l3-3m-3 3V10" />
          </svg>
        </label>

        <button
          type="submit"
          className="absolute right-2 top-1/2 -translate-y-1/2 rounded-full bg-[#333] p-2.5 text-white transition-colors hover:bg-[#444]"
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </button>
      </div>

      {selectedFile && (
        <div className="text-right">
          <span className="text-xs text-gray-400">
            Wybrano: <span className="text-gray-300">{selectedFile.name}</span>
          </span>
        </div>
      )}
    </form>
  );
};
