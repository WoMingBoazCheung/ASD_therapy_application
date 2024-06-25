## Note

Each folder contains the entriety of the frames of the videos in `../video_clips`, with the folders' names corresponding to the videos' names.

To decompose a video into its frames, just use `ffmpeg` and do the following:
```
ffmpeg -i [path to video] path/to/frames/folder/frame%04d.jpg
```
(or replace the 04 in `frame%04d.jpg` with how many available index digits you want, typically a lot since a long video will decompose into a lot of frames)