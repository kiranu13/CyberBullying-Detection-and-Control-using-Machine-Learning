const BACKEND_ORIGIN =
  import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'


export const resolveMediaUrl = (value) => {
  if (!value) {
    return ''
  }

  if (value.startsWith('http://') || value.startsWith('https://') || value.startsWith('blob:') || value.startsWith('data:')) {
    return value
  }

  if (value.startsWith('/')) {
    return `${BACKEND_ORIGIN}${value}`
  }

  return `${BACKEND_ORIGIN}/${value}`
}
