
export function diffWords(before = '', after = '') {
  const tokenize = (text) => text.match(/\s+|[^\s]+/g) || []

  const oldWords = tokenize(String(before))
  const newWords = tokenize(String(after))

  const dp = Array.from(
    { length: oldWords.length + 1 },
    () => Array(newWords.length + 1).fill(0)
  )

  for (let i = oldWords.length - 1; i >= 0; i--) {
    for (let j = newWords.length - 1; j >= 0; j--) {
      dp[i][j] = oldWords[i] === newWords[j]
        ? 1 + dp[i + 1][j + 1]
        : Math.max(dp[i + 1][j], dp[i][j + 1])
    }
  }

  const parts = []

  function push(type, text) {
    if (!text) return

    const last = parts[parts.length - 1]

    if (last && last.type === type) {
      last.text += text
    } else {
      parts.push({ type, text })
    }
  }

  let i = 0
  let j = 0

  while (i < oldWords.length && j < newWords.length) {
    if (oldWords[i] === newWords[j]) {
      push('same', oldWords[i])
      i++
      j++
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      push('del', oldWords[i])
      i++
    } else {
      push('add', newWords[j])
      j++
    }
  }

  while (i < oldWords.length) {
    push('del', oldWords[i])
    i++
  }

  while (j < newWords.length) {
    push('add', newWords[j])
    j++
  }

  return parts
}
