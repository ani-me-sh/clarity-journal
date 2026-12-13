// Small shared building blocks so pages stay short and look the same.

export function Card({ children, className = '' }) {
  return <div className={`rounded-xl border border-stone-200 bg-white p-6 shadow-sm ${className}`}>{children}</div>
}

export function Field({ label, ...inputProps }) {
  return (
    <label className="block">
      <span className="text-sm font-medium text-stone-700">{label}</span>
      <input
        className="mt-1 w-full rounded-lg border border-stone-300 px-3 py-2 outline-none focus:border-stone-500"
        {...inputProps}
      />
    </label>
  )
}

export function Button({ children, variant = 'primary', className = '', ...props }) {
  const styles = {
    primary: 'bg-stone-800 text-white hover:bg-stone-700',
    ghost: 'text-stone-600 hover:bg-stone-100',
    danger: 'text-red-700 hover:bg-red-50',
  }
  return (
    <button
      className={`rounded-lg px-4 py-2 text-sm font-medium disabled:opacity-50 ${styles[variant]} ${className}`}
      {...props}
    >
      {children}
    </button>
  )
}

export function ErrorBox({ error }) {
  if (!error) return null
  return <p className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>
}
