import { config } from '../config.js'

let landmarkerPromise = null
let lastDetectorMs = -1

async function getLandmarker() {
  if (!landmarkerPromise) {
    landmarkerPromise = (async () => {
      const { FilesetResolver, PoseLandmarker } =
        await import('@mediapipe/tasks-vision')

      const fileset = await FilesetResolver.forVisionTasks(config.wasmUrl)

      const landmarker = await PoseLandmarker.createFromOptions(fileset, {
        baseOptions: { modelAssetPath: config.poseModelUrl },
        runningMode: 'VIDEO',
        numPoses: 1,
      })

      lastDetectorMs = -1
      return landmarker
    })().catch((err) => {
      landmarkerPromise = null
      throw err
    })
  }

  return landmarkerPromise
}

function videoError(code) {
  const error = new Error(code)
  error.code = code
  return error
}

function checkAbort(signal) {
  if (signal?.aborted) {
    throw new DOMException('Aborted', 'AbortError')
  }
}

function waitForVideo(video, event, action, signal) {
  return new Promise((resolve, reject) => {
    let timer

    const cleanup = () => {
      clearTimeout(timer)
      video.removeEventListener(event, done)
      video.removeEventListener('error', fail)
      signal?.removeEventListener('abort', abort)
    }

    const done = () => {
      cleanup()
      resolve()
    }

    const fail = () => {
      cleanup()
      reject(videoError('video_unreadable'))
    }

    const abort = () => {
      cleanup()
      reject(new DOMException('Aborted', 'AbortError'))
    }

    if (signal?.aborted) {
      abort()
      return
    }

    video.addEventListener(event, done)
    video.addEventListener('error', fail)
    signal?.addEventListener('abort', abort, { once: true })

    timer = setTimeout(fail, 15000)

    try {
      action()
    } catch {
      fail()
    }
  })
}

async function seek(video, t, signal) {
  checkAbort(signal)

  if (
    Math.abs(video.currentTime - t) < 0.0001 &&
    video.readyState >= 2 &&
    !video.seeking
  ) return

  await waitForVideo(video, 'seeked', () => {
    video.currentTime = t
  }, signal)
}

// Pose extraction runs locally in the browser.
// This function does not upload the original video.
export async function extractPosesFromFile(
  file,
  { fps = config.extractionFps, onProgress, signal } = {}
) {
  checkAbort(signal)

  const url = URL.createObjectURL(file)
  const video = document.createElement('video')

  try {
    video.muted = true
    video.playsInline = true
    video.preload = 'auto'

    await waitForVideo(video, 'loadeddata', () => {
      video.src = url
    }, signal)

    if (!Number.isFinite(video.duration) || video.duration <= 0) {
      throw videoError('video_unreadable')
    }

    if (video.duration > config.maxVideoSeconds) {
      throw videoError('video_too_long')
    }

    const landmarker = await getLandmarker()
    checkAbort(signal)

    const frames = []
    const step = 1 / fps
    const baseMs = lastDetectorMs + 1

    onProgress?.(0)

    for (let t = 0; t <= video.duration; t += step) {
      checkAbort(signal)

      await seek(
        video,
        Math.max(0, Math.min(t, video.duration - 0.001)),
        signal
      )

      checkAbort(signal)

      const ts = video.currentTime

      const ms = Math.max(
        lastDetectorMs + 1,
        baseMs + Math.round(ts * 1000)
      )

      lastDetectorMs = ms

      const result = landmarker.detectForVideo(video, ms)
      const pose = result?.landmarks?.[0]

      frames.push({
        t: Number(ts.toFixed(4)),
        landmarks: pose && pose.length === 33
          ? pose.map((l) => [
              round(l.x),
              round(l.y),
              round(l.z),
              round(l.visibility ?? 0, 3)
            ])
          : null,
      })

      onProgress?.(Math.min(1, ts / video.duration))
    }

    const clean = frames.filter(
      (f, i) => i === 0 || f.t > frames[i - 1].t
    )

    onProgress?.(1)

    return {
      schema_version: 'taalmel.pose.v1',
      source: 'browser-mediapipe',
      video_key: null,
      fps,
      width: video.videoWidth,
      height: video.videoHeight,
      frames: clean,
    }
  } finally {
    video.pause()
    video.removeAttribute('src')
    video.load()
    URL.revokeObjectURL(url)
  }
}

function round(v, d = 5) {
  const p = 10 ** d
  return Math.round(v * p) / p
}