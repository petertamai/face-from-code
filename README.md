# Face from code

Draw your face with flat-colour triangles and save it as **one SVG text file**. No image generator, no AI picture model. Only code.

![800, 6,000, 30,000 and 120,000 triangles](example.jpg)

800 triangles = a potato. 6,000 = clearly you. 120,000 = very close to the photo.

## The fast way (2 minutes)

```bash
pip install opencv-python scipy numpy
python face_triangles.py face.jpg          # face in the middle of the photo
python face_triangles.py face.jpg --top    # face in the top half (a normal selfie)
```

You get four SVG files, four PNG previews and `side_by_side.png` next to your photo. Open an SVG in any browser and zoom in: it stays sharp, because it is shapes, not pixels.

## The Claude Code way (let it write the script for you)

Put your photo in an empty folder as `face.jpg`, open Claude Code there and paste:

```
Draw my face from face.jpg using only code, no image generator.
Write a Python script that:
1. finds the edges in the photo (Sobel on the grey image, slightly blurred)
2. drops N points on the photo at random: more points where the edges are strong, a few everywhere so flat areas are covered too, and about 5 times more in the middle of the photo, where my face is
3. connects the points into triangles (Delaunay triangulation, scipy.spatial.Delaunay)
4. gives each triangle ONE flat colour: the average colour of the photo under it
5. saves the result as an SVG that contains only <polygon> shapes (give each a thin outline in its own colour so no gaps show), plus a PNG preview
Make four versions: about 800, 6,000, 30,000 and 120,000 triangles (N points gives about 2N triangles). Show me the four previews side by side in one picture.
```

## How it works

1. Find the edges in the photo (Sobel).
2. Drop random points: more on strong edges, more on the face.
3. Join the points into triangles (Delaunay).
4. Give each triangle one flat colour: the average of the photo under it.
5. Write every triangle as a `<polygon>` into an SVG.

## What to expect (photo 1080 x 1920)

| Triangles | Looks like | SVG size |
|---|---|---|
| 800 | a potato with glasses | 0.08 MB |
| 6,000 | clearly you | 0.64 MB |
| 30,000 | a painted photo | 3.2 MB |
| 120,000 | very close to the photo | 12.7 MB |

Each size takes under 3 seconds on a laptop.

## Tips

- Sharp photo, light from the front.
- Want to count your stubble? Crop the photo to your face first, so all the triangles go on the face.
- Do not use a face detector for the "more points on the face" part: OpenCV's built-in one found no face in my selfie.
- Two things I tried first and you can skip: a face mesh with fixed points (you get a wire mask that looks like a fencing helmet), and stretching the photo over that mesh (your own skin on a floating mask).

MIT licence. Made by Piotr Tamulewicz with Claude Code.
