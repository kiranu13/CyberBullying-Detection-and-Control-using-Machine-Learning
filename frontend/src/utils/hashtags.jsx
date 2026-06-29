import React from 'react'
import { Link } from 'react-router-dom'

const HASHTAG_PATTERN = /#[A-Za-z0-9_]+/g

export const renderTextWithHashtags = (text, className = 'text-blue-600 dark:text-blue-400 font-medium') => {
  if (!text) {
    return null
  }

  const matches = [...text.matchAll(HASHTAG_PATTERN)]
  if (matches.length === 0) {
    return text
  }

  const fragments = []
  let lastIndex = 0

  matches.forEach((match, index) => {
    const [hashtag] = match
    const start = match.index ?? 0

    if (start > lastIndex) {
      fragments.push(text.slice(lastIndex, start))
    }

    fragments.push(
      <Link
        key={`${hashtag}-${start}-${index}`}
        to={`/search?q=${encodeURIComponent(hashtag)}`}
        className={className}
      >
        {hashtag}
      </Link>
    )

    lastIndex = start + hashtag.length
  })

  if (lastIndex < text.length) {
    fragments.push(text.slice(lastIndex))
  }

  return fragments
}
