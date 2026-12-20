type SegmentedControlProps<T extends string> = {
  label: string;
  options: readonly {
    value: T;
    label: string;
  }[];
  value: T;
  onChange: (value: T) => void;
};

function SegmentedControl<T extends string>({
  label,
  options,
  value,
  onChange,
}: SegmentedControlProps<T>) {
  return (
    <div>
      <p className="mb-2 font-semibold">{label}</p>

      <div className="flex rounded-2xl bg-[#e8ebee] p-1">
        {options.map((item) => (
          <button
            key={item.value}
            aria-pressed={value === item.value}
            onClick={() => onChange(item.value)}
            className={`flex-1 cursor-pointer rounded-xl py-2.5 text-sm transition-all ${
              value === item.value
                ? "bg-white font-medium text-[#802039] shadow-sm"
                : "text-neutral-800"
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export default SegmentedControl;
