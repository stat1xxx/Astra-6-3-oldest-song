"""4x super-resolution of the Nationalmuseet detail photo (Seikilos2.tif) with OpenCV's EDSR model.
pip install opencv-contrib-python-headless==4.10.0.84
model: https://github.com/Saafke/EDSR_Tensorflow/raw/master/models/EDSR_x4.pb"""
import cv2
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('EDSR_x4.pb'); sr.setModel('edsr', 4)
cv2.imwrite('up.png', sr.upsample(cv2.imread('inputs/Seikilos2.tif')))
