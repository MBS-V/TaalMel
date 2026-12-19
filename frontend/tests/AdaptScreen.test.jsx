import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import AdaptScreen from '../src/components/AdaptScreen.jsx'
import { t } from '../src/i18n.js'
import { fixture } from './fixtures.js'

function showWarning(warning, lang = 'hi') {
  const adaptation = {
    ...fixture(`mock_api/adaptation_17_20.${lang}.json`),
    warnings: [warning]
  }

  render(
    <AdaptScreen
      adaptation={adaptation}
      lang={lang}
      text={t(lang)}
      decision="proposed"
      busy={false}
    />
  )
}

describe('Adaptation warning localization', () => {
  it('translates missing beat information into Hindi', () => {
    showWarning(t('en').warnNoBeats)

    expect(screen.getByText(t('hi').warnNoBeats))
      .toBeInTheDocument()

    expect(screen.queryByText(t('en').warnNoBeats))
      .not.toBeInTheDocument()
  })

  it('translates unknown music offset into Hindi', () => {
    showWarning(t('en').warnNoOffset)

    expect(screen.getByText(t('hi').warnNoOffset))
      .toBeInTheDocument()

    expect(screen.queryByText(t('en').warnNoOffset))
      .not.toBeInTheDocument()
  })

  it('preserves unknown warnings in Hindi mode', () => {
    const warning = 'Additional timing information unavailable'
    showWarning(warning)

    expect(screen.getByText(warning))
      .toBeInTheDocument()
  })
})
