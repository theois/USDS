# USD for Shots

This is an experimental extension to Pixar's Universal Scene Description format for 3D scene assembly.

USDS is a codeless schema which extends USD to add references to image sequences.  This includes any 2D images which are involved in 
composing the final scene for rendering.

With current developments in Computer Vision, AI and Machine Learning (CVAIML) the distinction between 2D imagery and 3D scenes is becoming
increasingly blurred.

2D images can be provide 3D data about a scene (DepthMap, Gaussian Splats etc) and 3D models can be used to guide 2D images, either directly by
traditional rendering or as conditioning for Generative AI (Block Outs, ControlNets).

Additionally, in Visual Effects work, 2D live action Plates are tightly associated with 3D CGI backgrounds and can be thought of as a Layer
in the composition of the final Scene.

In other words, 2D elements should probably be treated as another primitive in the scene assembly, one which can either end up in the final render
(eg the Plate) or as a "proxy" for generated 3D assets (guide images etc).

USDS is *not* intended as an editorial format.  It does not define cuts, or in and out points.  It is also not used to conform time based elements or specify image compositing operations.

It **is** meant to simplify the assembly of complex scenes which are a combination of 2D elements, 3D primitives and synthetic elements derived either from 2D to 3D or from 3D to 2D.
