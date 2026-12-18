You are reviewing a monitor recording from a patient under anaesthesia. The
attached image has an ID in its title (for example w01) and three panels:
- Top: heart rate from the ECG and pulse rate from the pulse oximeter (PPG),
  over 2 minutes. The shaded area marks the 20 seconds shown below. A gap in a
  line means the monitor reported no value.
- Middle: the ECG waveform (lead II) for those 20 seconds.
- Bottom: the PPG waveform for the same 20 seconds. Its vertical axis is set to
  that patient's usual range during surgery. It has no physical unit.

The monitor may delay the PPG relative to the ECG. Do not treat a constant delay
between them as abnormal. When the monitor cannot find a pulse, it may
temporarily replace the PPG with a flat line or a band of noise.

In this recording the ECG heart rate is higher than the pulse rate, or the pulse
rate is missing. Choose the single most likely cause:

1 = PPG sensor misplaced or unresponsive
2 = Irregular heart rhythm, with some heartbeats not producing a detectable pulse
3 = Poor blood flow to the hand, with the sensor still correctly attached
4 = ECG noise or artifact, so the ECG heart rate is wrong

Use only what you can see in the image, without tools or web search. Always
choose one cause, even if you are unsure.

Reply with only one line of JSON, in this format:

{"id": "<image ID>", "cause": <1, 2, 3 or 4>, "confidence": <0 to 100>, "evidence": "<one sentence on what you saw>"}
