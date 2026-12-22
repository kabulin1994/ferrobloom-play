// 20 ms packets, mono. Box-filter before decimation at the actual device
// rate (including 44.1 kHz) and compand in the capture thread.
class RadioInput extends AudioWorkletProcessor {
  constructor() {
    super();
    this.frame = new Uint8Array(321);
    this.index = 1;
    this.phase = 0;
    this.sum = 0;
    this.n = 0;
    this.energy = 0;
    this.open = 0;
  }
  process(inputs) {
    const signal = inputs[0]?.[0];
    if (!signal) return true;
    for (let i = 0; i < signal.length; i++) {
      this.sum += signal[i];
      this.n++;
      this.phase += 16000;
      if (this.phase < sampleRate) continue;
      this.phase -= sampleRate;
      const v = this.sum / this.n;
      this.sum = this.n = 0;
      this.energy += v * v;
      const value = Math.min(32635, Math.abs(v) * 32768) + 132;
      const exponent = 24 - Math.clz32(value);
      this.frame[this.index++] = ~((v < 0 ? 128 : 0) | (exponent << 4) | ((value >> (exponent + 3)) & 15));
      if (this.index === 321) {
        if (this.energy > 0.002) this.open = 15;
        if (this.open > 0) {
          this.port.postMessage(this.frame);
          this.open--;
        }
        this.index = 1;
        this.energy = 0;
      }
    }
    return true;
  }
}
registerProcessor('squad-input', RadioInput);
