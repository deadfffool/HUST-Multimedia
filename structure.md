```mermaid
graph TD
    %% 根节点样式
    classDef root fill:#ffcc00,stroke:#333,stroke-width:2px,color:black;
    %% 场景节点样式
    classDef scene fill:#4d90fe,stroke:#333,stroke-width:2px,color:white;
    %% 镜头节点样式
    classDef shot fill:#e6f4ff,stroke:#333,stroke-width:1px,color:black;

    %% 根节点
    Root[("🎬 视频文件: The_godfather.mp4")]:::root

    %% === 场景划分 ===
    Root --> Scene1["场景 1: 开场引入<br/>(Frames 0 ~ 47)"]:::scene
    Root --> Scene2["场景 1: 室内对话交互<br/>(Frames 48 ~ 150)"]:::scene
    Root --> Scene3["场景 2: 人物特写<br/>(Frames 151 ~ 250)"]:::scene

    %% === 场景 1 的镜头 ===
    Scene1 --> S1_1["镜头 1 (0-47)<br/>黑屏缓慢拉起"]:::shot

    %% === 场景 2 的镜头 ===
    Scene2 --> S2_1["镜头 2 (48-115)<br/>室内对话全景"]:::shot
    Scene2 --> S2_2["镜头 3 (116-129)<br/>神父特写"]:::shot
    Scene2 --> S2_3["镜头 4 (129-150)<br/>对话者特写"]:::shot
    Scene2 --> S2_4["镜头 5 (151-195)<br/>婴儿特写"]:::shot


    %% === 场景 3 的镜头 ===
    Scene3 --> S3_1["镜头 6 (196-228)<br/>手特写"]:::shot
    Scene3 --> S3_2["镜头 7 (229-238)<br/>脸部特写"]:::shot
    Scene3 --> S3_3["镜头 8 (239-250)<br/>背影特写"]:::shot
```