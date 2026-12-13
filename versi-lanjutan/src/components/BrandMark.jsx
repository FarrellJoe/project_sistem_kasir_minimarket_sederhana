/**
 * Komponen brand: satu-satunya markup logo di varian React.
 * Ukuran mengikuti brand guidelines: mark 24 px dalam tile 36 px (md),
 * mark 32 px dalam tile 48 px (lg).
 */
const SIZES = {
  md: { tile: 'h-9 w-9 rounded-lg bg-white', mark: 24, name: 'text-lg font-semibold' },
  lg: { tile: 'h-12 w-12 rounded-xl bg-white', mark: 32, name: 'text-2xl font-bold' },
};

export default function BrandMark({ size = 'md', subtitle, className = '' }) {
  const s = SIZES[size] ?? SIZES.md;
  const base = import.meta.env.BASE_URL;
  return (
    <div className={`flex items-center gap-2.5 ${className}`.trim()}>
      <span className={`grid shrink-0 place-items-center ${s.tile}`} aria-hidden="true">
        <img
          src={`${base}brand/logo-symbol@2x.png`}
          alt=""
          width={s.mark}
          height={s.mark}
          className="block"
        />
      </span>
      <span className={subtitle ? 'grid gap-1' : ''}>
        <span className={`font-heading leading-none ${s.name}`}>Brahamart</span>
        {subtitle ? <span className="text-sm text-indigo-200">{subtitle}</span> : null}
      </span>
    </div>
  );
}
