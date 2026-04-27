import type { Song as SongType } from '../../types';

interface SongProps {
    song: SongType;
}

export const Song = ({ song }: SongProps) => {
    return(
        <div className='w-full rounded-3xl border border-[#333] bg-[#1e1e20] p-5 transition-colors hover:border-[#444]'>
            <div className='flex flex-col items-center text-center'>
                <h3 className='text-lg font-bold text-white md:text-xl'>
                    {song.title} - {song.artist}
                </h3>
                <p className='mt-1 text-xs text-gray-400 md:text-sm'>
                    {song.album} - {song.year}
                </p>

                <div className='mt-6 flex w-full items-center gap-x-3 px-2'>
                    <button className='flex h-8 w-8 shrink-0 items-center justify-center transition-transform hover:scale-110'>
                        <svg className='h-8 w-8 fill-none stroke-current text-white stroke-[2.25]' viewBox="0 0 24 24">
                            <path strokeLinecap='round' strokeLinejoin='round' d="M5.25 5.25L18.75 12L5.25 18.75V5.25Z"/>
                        </svg>
                    </button>
                    <div className="h-0.5 grow rounded-full bg-white/90"></div>
                    <span className="shrink-0 font-mono text-[11px] text-white md:text-sm">
                        30:00s
                    </span>
                </div>
            </div>
        </div>
    );
}