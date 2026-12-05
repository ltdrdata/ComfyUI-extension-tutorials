// A 2D canvas keeps each color multiplied by its alpha, which loses the color of a transparent pixel. WebGL keeps the color.
function copy_image(image) {
	const canvas = document.createElement('canvas');
	canvas.width = image.width;
	canvas.height = image.height;
	const gl = canvas.getContext('webgl', { premultipliedAlpha: false });
	if(!gl)
		return;
	const program = gl.createProgram();
	const shaders = [
		[gl.VERTEX_SHADER, 'attribute vec2 p; varying vec2 t; void main() { t = vec2(p.x, -p.y) * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }'],
		[gl.FRAGMENT_SHADER, 'precision highp float; varying vec2 t; uniform sampler2D s; void main() { gl_FragColor = texture2D(s, t); }'],
	];
	for(const [type, source] of shaders) {
		const shader = gl.createShader(type);
		gl.shaderSource(shader, source);
		gl.compileShader(shader);
		gl.attachShader(program, shader);
	}
	gl.bindAttribLocation(program, 0, 'p');
	gl.linkProgram(program);
	gl.useProgram(program);
	gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
	gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
	gl.enableVertexAttribArray(0);
	gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
	gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
	for(const name of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER])
		gl.texParameteri(gl.TEXTURE_2D, name, gl.NEAREST);
	for(const name of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T])
		gl.texParameteri(gl.TEXTURE_2D, name, gl.CLAMP_TO_EDGE);
	gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
	gl.drawArrays(gl.TRIANGLES, 0, 3);
	// A picture over the size limit of the GPU is not drawn.
	const drawn = gl.getError() == gl.NO_ERROR && gl.drawingBufferWidth == image.width && gl.drawingBufferHeight == image.height;
	const copy = drawn ? canvas.toDataURL('image/png') : undefined;
	gl.getExtension('WEBGL_lose_context')?.loseContext();
	return copy;
}
