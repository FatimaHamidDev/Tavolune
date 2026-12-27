import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";
import { clip } from "../lib/motion";

// The video holds the colours on top and the shape (white = visible) below.
// This small shader joins them, so the dish turns on a see-through background.
const VERTEX = "attribute vec2 p; varying vec2 v; void main() { v = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }";
const FRAGMENT = `precision mediump float; varying vec2 v; uniform sampler2D t;
void main() {
  float a = clamp((texture2D(t, vec2(v.x, v.y * 0.5)).r - 0.02) / 0.96, 0.0, 1.0);
  gl_FragColor = vec4(min(texture2D(t, vec2(v.x, v.y * 0.5 + 0.5)).rgb, vec3(a)), a);
}`;

function painter(canvas) {
  const gl = canvas.getContext("webgl");
  if (!gl) return null;
  const program = gl.createProgram();
  [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]].forEach(([type, source]) => {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(program, shader);
  });
  gl.linkProgram(program);
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(gl.getAttribLocation(program, "p"), 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(side => gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE));
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
  return {
    draw(video) {
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, video);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
    free: () => gl.getExtension("WEBGL_lose_context")?.loseContext()
  };
}

// One slow turn of a dish. The parent calls:
//   load()   start downloading            start()  play from the front, false if it isn't ready yet
//   stop()   fade out and stop            draw()   on every frame, returns how visible the turn is, 0 to 1
const SpinClip = forwardRef(function SpinClip({ id, room = 1.15 }, ref) {
  const video = useRef(), canvas = useRef(), paint = useRef();
  const now = useRef({ playing: false, shown: 0 });

  useImperativeHandle(ref, () => ({
    load() { video.current.preload = "auto"; },
    start() {
      const element = video.current, state = now.current;
      if (element.readyState < 3) return false;
      paint.current ??= painter(canvas.current);
      if (!paint.current) return true; // no WebGL: the dish simply stays closed
      element.currentTime = 0;
      state.playing = true;
      element.play().catch(() => { state.playing = false; });
      return true;
    },
    stop() { now.current.playing = false; },
    draw(delta, width) {
      const element = video.current, state = now.current;
      if (element.ended) state.playing = false;
      const goal = state.playing && !element.paused && !element.seeking && element.currentTime > 0 ? 1 : 0;
      state.shown = Math.min(1, Math.max(0, state.shown + (goal ? 1 : -1) * delta / 0.18));
      if (state.shown > 0) paint.current?.draw(element);
      else if (!state.playing && !element.paused) element.pause();
      canvas.current.style.width = `${width * room}px`;
      canvas.current.style.opacity = state.shown;
      return state.shown;
    }
  }), [room]);

  useEffect(() => () => paint.current?.free(), []);

  return (
    <div className="pointer-events-none absolute inset-0" aria-hidden="true">
      <video ref={video} src={clip(id)} preload="none" muted playsInline tabIndex={-1} className="absolute left-0 top-0 h-px w-px opacity-0" />
      <canvas ref={canvas} width="704" height="640" className="spin-canvas absolute max-w-none left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 opacity-0" />
    </div>
  );
});
export default SpinClip;
