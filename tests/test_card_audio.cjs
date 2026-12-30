const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const root = path.resolve(__dirname, '..');

function cardClass() {
  let Card;
  const context = vm.createContext({
    HTMLElement: class {}, console, TextDecoder, Uint8Array, DataView, Set, Map,
    atob, navigator: {}, document: { querySelectorAll: () => [] },
    window: {}, MutationObserver: class { observe() {} },
    customElements: { get() {}, define(name, value) { Card = value; } },
    requestAnimationFrame() {}, setTimeout() {},
  });
  vm.runInContext(fs.readFileSync(path.join(root, 'custom_components/pipecat_assist/www/pipecat-assist-card.js'), 'utf8'), context);
  return { Card, context };
}

test('both voice panels wait for complete Spanish and German farewells', () => {
  const { context } = cardClass();
  const editor = fs.readFileSync(path.join(root, 'addons/pipecat_assist/ui-src/src/main.jsx'), 'utf8');
  const declarations = editor.slice(editor.indexOf('const END_CONVERSATION_PATTERNS'), editor.indexOf('const ASSISTANT_CARD_TRANSLATIONS'));
  const matcher = editor.slice(editor.indexOf('function shouldEndConversation'), editor.indexOf('function assistantCardT'));
  const inEditor = vm.runInNewContext(declarations + matcher + 'shouldEndConversation');
  for (const match of [context.shouldEndConversation, inEditor]) {
    for (const text of ['¡Adiós!', 'Gracias', 'Hasta mañana', 'Tschüß', 'Okay, fertig', 'Bis später!']) {
      assert.equal(match(text, false), false, text);
      assert.equal(match(text), true, text);
    }
    for (const text of ['Gracias, y apaga la cocina', 'Déjalo a 22', 'Stopp die Musik im Büro']) {
      assert.equal(match(text), false, text);
    }
  }
});

test('dashboard names render as escaped text, not HTML', () => {
  const { Card } = cardClass();
  const card = new Card();
  card.shadowRoot = { innerHTML: '', querySelector: () => ({}) };
  card.syncTranscriptDom = card.ensureVisualizer = card.attachAudio = () => {};
  const cases = [
    ['<img src=x onerror="alert(1)">', '&lt;img src=x onerror=&quot;alert(1)&quot;&gt;'],
    ['</h3><svg onload=alert(1)>', '&lt;/h3&gt;&lt;svg onload=alert(1)&gt;'],
    ['Kitchen & "Living" \'Room\'', 'Kitchen &amp; &quot;Living&quot; &#039;Room&#039;'],
    ['Pipecat Assist', 'Pipecat Assist'],
    ['', 'Pipecat Assist'],
    [undefined, 'Pipecat Assist'],
  ];
  for (const [name, expected] of cases) {
    card.config = { name };
    card.render();
    assert.equal(card.shadowRoot.innerHTML.match(/<h3>([\s\S]*?)<\/h3>/)[1], expected);
  }
});

test('audio is primed before the first network or microphone await', async () => {
  const { Card, context } = cardClass();
  const card = new Card();
  const order = [];
  context.navigator.mediaDevices = { getUserMedia: async () => { order.push('microphone'); throw Error('test stop'); } };
  card.t = key => key;
  card.primePlayback = () => { order.push('audio'); return Promise.resolve(); };
  card.render = card.clearTranscriptData = card.cancelLocalSpeechResume = card.resetAudioElement = card.fail = () => {};
  card.waitForAudioSessionRelease = async () => {};
  card.loadAddonConfig = async () => { order.push('network'); return {}; };
  await card.start();
  assert.deepEqual(order, ['audio', 'network', 'microphone']);
});

test('PCM playback keeps the configured prebuffer without adding it to every packet', () => {
  const { Card } = cardClass();
  const card = new Card();
  const starts = [];
  card.t = key => key;
  card.audioBufferMs = () => 120;
  card.playbackNodes = new Set();
  card.playbackContext = { state: 'running', currentTime: 0,
    createBuffer: (_, size, rate) => ({ duration: size / rate, getChannelData: () => new Float32Array(size) }),
    createBufferSource: () => ({ connect() {}, disconnect() {}, start(at) { starts.push(at); } }) };
  const packet = Buffer.alloc(1920).toString('base64');
  card.playPcm(packet);
  card.playbackContext.currentTime = 0.07;
  card.playPcm(packet);
  assert.equal(starts[0], 0.12);
  assert.equal(starts[1], 0.16);
});

test('WebRTC keeps a muted decoder driver while Web Audio owns audible output', async () => {
  const { Card, context } = cardClass();
  const card = new Card();
  let plays = 0;
  const driver = { play: async () => { plays++; } };
  context.document.createElement = () => driver;
  card.remoteStream = {};
  let connected = false;
  card.playbackContext = { createMediaStreamSource: () => ({ connect() { connected = true; } }) };
  card.attachAudio();
  card.attachAudio();
  await Promise.resolve();
  assert.equal(plays, 1);
  assert.equal(driver.muted, true);
  assert.equal(driver.srcObject, card.remoteStream);
  assert.ok(connected);
});

test('relay interim STT corrections are replaced, not appended to final words', () => {
  const { Card } = cardClass();
  const card = new Card();
  Object.assign(card, { currentUserText: '', userTranscript: '', partialTranscript: '', currentUserUpdatedAt: 0, lastAssistantTextAt: 0 });
  card.assistantEchoReferences = () => [];
  card.setCurrentUserCaption = text => { card.caption = text; };
  const event = (text, final) => card.applyRelayUserText({ type: 'user-transcription', data: { text, final } });
  event('Odpowiedz.', true);
  event('Tylko jednym krótkim zdaniu', false);
  event('Tylko jednym krótkim zdaniem.', true);
  event('Czy dobrze mnie widz', false);
  event('Czy dobrze mnie słyszysz?', true);
  assert.equal(card.caption, 'Odpowiedz. Tylko jednym krótkim zdaniem. Czy dobrze mnie słyszysz?');
});

for (const sampleRate of [48000, 44100]) {
  test(`worklet produces PCM16 at 16 kHz from ${sampleRate} Hz with anti-alias filtering`, () => {
    let Processor;
    const packets = [];
    const context = vm.createContext({ sampleRate, AudioWorkletProcessor: class { constructor() { this.port = { postMessage(data) { packets.push(new Uint8Array(data)); } }; } },
      registerProcessor(_, value) { Processor = value; }, Float32Array, DataView, ArrayBuffer, Math });
    vm.runInContext(fs.readFileSync(path.join(root, 'custom_components/pipecat_assist/www/pipecat-assist-audio-worklet.js'), 'utf8'), context);
    function rms(frequency) {
      packets.length = 0;
      const processor = new Processor();
      for (let offset = 0; offset < sampleRate; offset += 128) {
        const input = Float32Array.from({ length: Math.min(128, sampleRate - offset) }, (_, i) => Math.sin(2 * Math.PI * frequency * (offset + i) / sampleRate) * 0.5);
        processor.process([[input]]);
      }
      assert.ok(Math.abs(packets.length * 320 - 16000) <= 320);
      const bytes = Buffer.concat(packets.map(p => Buffer.from(p)));
      const samples = new Int16Array(bytes.buffer, bytes.byteOffset, bytes.byteLength / 2);
      return Math.sqrt(samples.reduce((sum, value) => sum + value * value, 0) / samples.length);
    }
    assert.ok(rms(12000) < rms(1000) * 0.03);
  });
}
