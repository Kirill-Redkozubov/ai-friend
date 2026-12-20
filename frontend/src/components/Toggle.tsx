import type { ReactNode } from "react";

type ToggleProps = {
  label: string;
  icon: ReactNode;
  checked: boolean;
  onChange: (value: boolean) => void;
};

function Toggle({ label, icon, checked, onChange }: ToggleProps) {
  return (
    <label className="flex cursor-pointer items-center gap-3">
      {icon}

      <span className="flex-1">{label}</span>

      <input
        type="checkbox"
        className="peer sr-only"
        checked={checked}
        onChange={(event) => onChange(event.target.checked)}
      />

      <span className="relative h-7 w-13 rounded-full bg-gray-300 transition-colors after:absolute after:top-1 after:left-1 after:size-5 after:rounded-full after:bg-white after:transition-transform peer-checked:bg-[#802039] peer-checked:after:translate-x-6 peer-focus-visible:ring-2 peer-focus-visible:ring-[#802039]" />
    </label>
  );
}

export default Toggle;
