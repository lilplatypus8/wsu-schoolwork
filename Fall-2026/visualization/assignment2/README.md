# Assignment 2 Visualization

## Explanation

- The idea of this visualization is pretty simple. When started, the program will display two screens,
  one which is the original security footage and one which is the processed visualization.

- To start the visualization, open the visualization in your terminal with the command
  `python visualize.py source destination`, where `source` is the input `.mov` file you want
  to process and `destination` is the location of the output `.mp4` file with the process visualization.

- Once it begins, you will see the original footage and the processed visualization
  of the selected input file. The visualization creates a bounding box
  over any movement in the footage by using a background subtractor to get the
  foreground mask of the current frame and creating a countour over the movement.
  Anything outside the box is also dimmed so as to better showcase what exactly is moving.

- The visualization also has very basic playback capabilities, with the abilities to
  pause/resume or fast-forward the footage. Pressing `p` will pause the footage on the current
  frame, and pressing `p` again will resume the footage. Pressing `f` will fast forward the footage
  by 5 seconds. Also, the visualization can be quit entirely by pressing `q` at anytime.

- The visualization will be saved in the file given by the `destination` argument, where it can
  be played back through your system's mp4-viewer. This file will include any fast-forwards inputs
  you made when watching the visualization initially, as well as quit the video when you quit the visualization.

## Anomalies

- I also want to mention a few minor quirks in the visualization. The big one being that sometimes
  you will see a number of tiny boxes appear, usually right after camera angles change. This is due to the camera
  movement being considered motion by the background subtractor, causing most of the screen to be considered
  part of the foreground mask. Then, while the mask is re-settling, the program detects a bunch of little bits of
  movement and tries to draw boxes around them. I did as much as I could to minimize these faulty detections,
  but you will see a few here and there during the visualization.

- Another quirk is related to the previous one. Because the program detects the entire screen as part of the
  foreground mask during camera movement, it would also create a massive bounding box around most of the screen,
  causing the footage to un-dim during the camera shift. To fix this, I have the program completely cease bounding
  box generation during camera changes, so as to keep the change in lighting from being so jarring. Unfortunately,
  this sometimes causes the program to not detect movement happening during the camera change, but I decided this
  was ultimately the best compromise I could think of.
