import { useState, useRef, type ChangeEvent, type FormEvent } from 'react';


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
  const fileInputRef = useRef<HTMLInputElement | null>(null);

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
  };

  const handleClearFile = () => {
    setSelectedFile(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <form onSubmit={handleSubmit} className="w-full">
      {selectedFile && (
        <div className="mb-2 flex items-center justify-between rounded-full bg-purple-500/10 border border-purple-500/20 px-4 py-1.5 text-purple-300 text-xs font-semibold w-fit transition-all duration-300 animate-fadeIn">
          <span className="truncate max-w-[200px] md:max-w-md">📎 {selectedFile.name}</span>
          <button
            type="button"
            onClick={handleClearFile}
            className="ml-2 text-purple-400 hover:text-purple-200 transition-colors cursor-pointer"
            title="Usuń plik"
          >
            ✕
          </button>
        </div>
      )}

      <div className="relative w-full">
        <input
          type="text"
          value={query}
          onChange={(e: ChangeEvent<HTMLInputElement>) => setQuery(e.target.value)}
          placeholder="Opisz vibe, nastrój, gatunek lub załaduj plik audio..."
          className="w-full rounded-full border py-4 pl-14 pr-14 text-gray-100 bg-[#1e1e20] border-[#333] focus:border-[#555] transition-all duration-300 placeholder:text-gray-500 focus:outline-none"
        />

        <label className={`absolute left-2 top-1/2 -translate-y-1/2 cursor-pointer rounded-full p-2.5 transition-all duration-200 active:scale-95 ${
          selectedFile
            ? 'bg-purple-500/20 text-purple-300 border border-purple-500/35 hover:bg-purple-500/30'
            : 'bg-[#333] text-white hover:bg-[#444]'
        }`}>
          <input
            ref={fileInputRef}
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
          className={`absolute right-2 top-1/2 -translate-y-1/2 rounded-full p-2.5 text-white transition-all duration-300 active:scale-95 ${
            query.trim() || selectedFile
              ? 'bg-purple-600 hover:bg-purple-500 shadow-lg shadow-purple-500/20'
              : 'bg-[#333] hover:bg-[#444]'
          }`}
        >
          <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </button>
      </div>
    </form>
  );
};

