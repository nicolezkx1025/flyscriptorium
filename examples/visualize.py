"""Visualize actual toy-engine spikes and the existing mechanical renderer."""
from PIL import Image, ImageDraw
from render.typewriter import Scene, load_events

def draw(decision, events, out, seed):
    img = Image.new("RGB", (960, 460), "#101923"); d = ImageDraw.Draw(img)
    d.text((30, 20), "SYNTHETIC TOY NETWORK | actual simulated spikes | seed=" + str(seed), fill="white")
    for x in [0,20,40,60,80,100,120]:
        px = 60 + x / 120 * 850
        d.line((px,65,px,360), fill="#253746"); d.text((px,370), str(x), fill="white")
    for t, idx in zip(decision.spikes.t, decision.spikes.idx):
        x=60+float(t)/120*850; y=65+float(idx)/4096*290
        d.point((x,y), fill="#b4e6df")
    d.text((30, 400), "time (ms), x-axis | neuron index 0..4095, top to bottom", fill="white")
    d.text((30, 425), "Readout counts a/b/c: " + str(decision.counts) + " | not a biological recording", fill="#efcc8b")
    img.save(out / "spikes.png")
    scene = Scene(load_events(str(out / "events.jsonl")), 640, 360, 12, verbose=False)
    scene.model_caption = "SYNTHETIC LIF | 4,096 units | dt 1 ms"
    frames=[]
    for i in range(32):
        scene.advance(i * 250.0)
        frame=scene.compose().resize((640,360), Image.Resampling.LANCZOS)
        if i==20:frame.save(out / "typewriter.png")
        frames.append(frame.quantize(colors=96))
    frames[0].save(out / "typewriter.gif", save_all=True, append_images=frames[1:], duration=125, loop=0)
