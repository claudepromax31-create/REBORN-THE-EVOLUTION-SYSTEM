# Tools and limits

This note records what FreeBuff can use now. It will be updated as the pipeline is chosen.

## Available tools
- FreeBuff assistant workspace: Python 3.11, Node.js 24, ImageMagick, git, curl.
- FreeBuff Code chats: cloud workspace with a terminal, where Python and Node packages can be installed into the project folder.
- Image generation for concept art and visual references.
- GitHub access for file commits, branches and pull requests.
- Possible free tools to add for 3D and animation: Blender (procedural modelling, VFX, rendering), FFmpeg (video assembly). Neither is installed in the assistant workspace at the moment.

## Rendering capabilities
- Assistant workspace: 2 CPU cores, 7 GB RAM, no GPU.
- CPU rendering only. Real-time or path-traced anime scenes at full quality are not possible here.
- Realistic targets: 2D or 2.5D compositing, pre-rendered stills, stylised shaders and short low-resolution test clips.
- Heavy 3D renders need a GPU machine or a render farm, which the owner must provide.

## Current limitations
- No GPU and no Blender or FFmpeg in the assistant workspace yet.
- Cloud workspaces stop after long commands, so renders must be split into short steps.
- ChatGPT and FreeBuff do not share a live memory. They share only this repository.
- The owner must supply creative decisions and approval for milestones.
