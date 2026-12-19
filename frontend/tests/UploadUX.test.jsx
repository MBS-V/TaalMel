import { act, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, it, vi } from 'vitest'
import { fakeClient } from './fixtures.js'
import ProcessingScreen from '../src/components/ProcessingScreen.jsx'
import { t } from '../src/i18n.js'

vi.mock('../src/lib/extractPoses.js', () => ({
  extractPosesFromFile: vi.fn()
}))

import { extractPosesFromFile } from '../src/lib/extractPoses.js'
import App from '../src/App.jsx'

async function prepareUpload() {
  const user = userEvent.setup()
  const client = fakeClient()
  client.mode = 'api'

  const { container } = render(<App client={client} />)

  const ref = new File(['reference'], 'reference.mp4', {
    type: 'video/mp4'
  })
  const reh = new File(['rehearsal'], 'rehearsal.mp4', {
    type: 'video/mp4'
  })

  await user.upload(container.querySelector('#ref-file'), ref)
  await user.upload(container.querySelector('#reh-file'), reh)
  await user.click(container.querySelector('#video-consent'))

  return { user, container, ref, reh }
}

it('shows the warning during upload in English', () => {
  render(<ProcessingScreen stage="uploading" text={t('en')} />)
  expect(screen.getByText(t('en').keepScreenOpen)).toBeInTheDocument()
})

it('shows the warning during extraction in Hindi', () => {
  render(<ProcessingScreen stage="extracting_reference" text={t('hi')} />)
  expect(screen.getByText(t('hi').keepScreenOpen)).toBeInTheDocument()
})

it('hides the warning during server-side processing', () => {
  render(<ProcessingScreen stage="running" text={t('en')} />)
  expect(screen.queryByText(t('en').keepScreenOpen)).not.toBeInTheDocument()
})

it('preserves selected videos and consent after cancellation', async () => {
  extractPosesFromFile.mockReset()
  let complete
  extractPosesFromFile.mockImplementationOnce(
    () => new Promise(resolve => { complete = resolve })
  )

  const { user, container, ref, reh } = await prepareUpload()

  await user.click(screen.getByRole('button', {
    name: 'Analyse my rehearsal'
  }))

  await user.click(screen.getByRole('button', {
    name: t('en').cancel
  }))

  expect(container.querySelector('#ref-file').files[0]).toBe(ref)
  expect(container.querySelector('#reh-file').files[0]).toBe(reh)
  expect(container.querySelector('#video-consent')).toBeChecked()

  await act(async () => { complete({}) })

  expect(screen.getByRole('button', {
    name: 'Analyse my rehearsal'
  })).toBeEnabled()
})

it.each(['reference', 'rehearsal'])(
  'shows duration error under the %s video and preserves selections',
  async (field) => {
    extractPosesFromFile.mockReset()

    const error = Object.assign(new Error('video_too_long'), {
      code: 'video_too_long'
    })

    if (field === 'rehearsal') {
      extractPosesFromFile.mockResolvedValueOnce({})
    }

    extractPosesFromFile.mockRejectedValueOnce(error)

    const { user, container, ref, reh } = await prepareUpload()

    await user.click(screen.getByRole('button', {
      name: 'Analyse my rehearsal'
    }))

    const id = field === 'reference' ? '#ref-file' : '#reh-file'
    const picker = container.querySelector(id).closest('.file-picker')

    expect(await within(picker).findByRole('alert'))
      .toHaveTextContent(t('en').errors.video_too_long)

    expect(container.querySelector('#ref-file').files[0]).toBe(ref)
    expect(container.querySelector('#reh-file').files[0]).toBe(reh)

    expect(screen.getByRole('button', {
      name: 'Analyse my rehearsal'
    })).toBeDisabled()

    const replacement = new File(['new'], 'replacement.mp4', {
      type: 'video/mp4'
    })

    await user.upload(container.querySelector(id), replacement)

    expect(within(picker).queryByRole('alert')).not.toBeInTheDocument()

    expect(screen.getByRole('button', {
      name: 'Analyse my rehearsal'
    })).toBeEnabled()
  }
)
