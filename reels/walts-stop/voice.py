"""Read the script aloud with the Kokoro voice model (Apache 2.0, runs offline).
   python voice.py OUT.wav VOICE SPEED "line one" "line two" ...     a number on its own is a pause in seconds"""
import os, sys, numpy as np, sherpa_onnx as so, soundfile as sf
V = {n: i for i, n in enumerate('af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa'.split())}
def load(threads=2):
    m = os.environ['KOKORO']; k = so.OfflineTtsKokoroModelConfig(model=m + '/model.onnx', voices=m + '/voices.bin', tokens=m + '/tokens.txt', data_dir=m + '/espeak-ng-data', dict_dir=m + '/dict', lexicon=m + '/lexicon-us-en.txt', lang='en-us')
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=k, num_threads=threads)))
def read(tts, lines, voice, speed=.9):
    out = []
    for l in lines:
        try: out.append(np.zeros(int(float(l) * 24000), 'f')); continue
        except ValueError: pass
        a = np.array(tts.generate(l, sid=V[voice], speed=speed).samples, 'f'); on = np.where(abs(a) > .01)[0]; out.append(a[max(0, on[0] - 600):on[-1] + 2400])
    return np.concatenate(out)
if __name__ == '__main__':
    a = read(load(), sys.argv[4:], sys.argv[2], float(sys.argv[3])); sf.write(sys.argv[1], a, 24000); print(sys.argv[1], round(len(a) / 24000, 1), 's')
