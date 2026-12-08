Docker - open source, fixes the 'it runs on my machine tho' problem. Can have the whole app environment in a container, it wil have all the dependencies. 
They are lightweight virtualization, reproducible, good for deployment. Docker sits on top of Host OS. 
Dockerfiles - a txt file contains commands to build an image
Images - read only, immutable. A lightweight standalone, executable package that includes everything needed to run a piece of software, includes code, runtime, libraries, env, and config files.
Containers - the runtime instance of an image. It is isolated from the host and other containers. Has its own file system, can be started stopped, deleted.

https://docs.docker.com/engine/storage/volumes/

Create a Network to attach two independent containers. You create the network first (tie it to the first container), then attach the 2nd containter to the first container.

Docker compose helps you define and share multi-container applications. With one yaml file, you define the services and the commands and it will spin up the containers in one command.

https://youtu.be/PHsC_t0j1dU

-----

