# VFS · AI ვიდეო და ადგილობრივი წარმოება

სტუდიის კოორდინატორი ისევ $vfs-studio-ა. ახალი მარშრუტი ირთვება AI ვიდეოს, ანიმეს, ანიმაციის გენერაციის ან კონკრეტული სქილის მოთხოვნისას. ძველი დავალებების თანმიმდევრობა და JSON v1 უცვლელია.

## პირველი გაშვება
VS Code-ის ტერმინალში გამოიყენე პროექტის Python გარემო. Windows-ზე python-ის ნაცვლად შეგიძლია პირდაპირ .\.venv\Scripts\python.exe გაუშვა.

```sh
python -m pip install -r requirements.txt
python local_video.py doctor
python video.py routes
python video.py routes local_tts_and_audio
python video.py plan examples/ai-video.json
python -m unittest -v
```

ეს მაგალითი ქსელურ გენერაციას არ იწყებს. doctor ამოწმებს ლოკალურ პორტებს, CLI ხელსაწყოებსა და Python მოდულებს. GPU-ს მეხსიერება და მოდელების მზადყოფნა ცალკე გადაამოწმე. არარსებული სერვისის ნაცვლად ფასიან მოდელს არ ვიძახებთ. სქილები საჭიროებისას იტვირთება, AI მოდელები ამ რეპოზიტორიას არ მოყვება.

Codex-ში საცდელი დავალება:

> $vfs-studio გამოიყენე video_preproduction და local_vision_qa. შეამოწმე examples/ai-video.json, მაჩვენე კადრები, რისკები და დუბლების რაოდენობა. იმუშავე მხოლოდ დაგეგმვის რეჟიმში. არ გამოიძახო გარე სერვისი.

## მარშრუტები
სრული რუკაა [routes.json](../vfs_video/routes.json). ცხრილში მოცემულ სახელებს Codex-ში vfs- პრეფიქსი და ტირეებით გამოყოფილი სიტყვები შეესაბამება.

| სფერო | არსებული აგენტები | ადგილობრივი სქილები |
|---|---|---|
| video_preproduction | writer, director | local_ffmpeg_engine |
| visual_prompt_craft | prompt | local_comfyui_bridge |
| visual_consistency | continuity, prompt | local_comfyui_bridge, local_vision_qa |
| motion_physics_control | director, prompt | local_frame_interpolator, local_vision_qa |
| audio_lipsync_pipeline | voice, sync, sound | local_audio_toolkit, local_lipsync_runner |
| video_postproduction | editor, captions, sound | local_video_upscaler, local_frame_interpolator, local_ffmpeg_engine |
| video_pipeline_qa | qc, critic | local_vision_qa |

$vfs-local-audio-toolkit ასევე იღებს რეესტრის მეტსახელს local_tts_and_audio. არსებული studio.py check ამოწმებს ექვს შემოქმედებით როლს. ახალი გზით გამოიყენე python video.py team FOLDER. იგი team ფუნქციას იზოლირებულად აწვდის ძველ გამოტოვებულ require სახელს არსებული need ფუნქციით. პირვანდელ studio.py team-ში ეს დეფექტი რჩება. არც ერთი შემოქმედებითი როლი, ტესტი ან workflow არ იცვლება.

## ხარჯის წესები
1. დაიწყე წინასწარ დამტკიცებული PNG-ით ან მხოლოდ ადგილობრივი ComfyUI გრაფით. ფასიანი Text-to-Video აკრძალულია.
2. Ollama-ს ლოკალურმა ვიზუალურმა მოდელმა უნდა დაადასტუროს სახე, თითები, კომპოზიცია, იდენტობა და სტილი. მოწმდება ყველა საწყისი კადრი, მიღებული ვიდეოს ნიმუშები და ადგილობრივი AI გადიდება. საეჭვო პასუხი აჩერებს პროცესს. ყველა კადრის შემოწმებასა და ადამიანის თანხმობას ნიმუშები ვერ ცვლის.
3. ერთადერთი შესაძლო ფასიანი ოპერაციაა ცალკე დამტკიცებული I2V დუბლი — Standard, 720p, 5 წამი. არ გამოიყენო Pro, ფასიანი HD/4K, fps, upscale ან Extend. წარუმატებელი ფასიანი მოთხოვნა ავტომატურად არ მეორდება. გადაამოწმე მიმწოდებლის ისტორია, მათ შორის timeout-ის შემდეგ.
4. მონტაჟი, გაფართოება, ინტერპოლაცია, ხმები, სუბტიტრები და ექსპორტი ლოკალურია. ენერგია და ტექნიკა მაინც ხარჯია. კრედიტების დაზოგვის კონკრეტული პროცენტი გარანტირებული არ არის.
5. გაგრძელებისას ბოლო კადრი FFmpeg-ით ამოიღე და თავიდან შეამოწმე. საჭიროებისას ლოკალურად შეაკეთე და ახალი ვერსია დაიწყე. ხელახალი დამტკიცების გარეშე დახარჯული დუბლი არ გაიმეორო.

## მასალები და ქრონომეტრაჟი
[მაგალითის](../examples/ai-video.json) ასლი შეინახე runs/PROJECT/input-ში. ფაილები მიუთითე ამავე საქაღალდის მიმართ. გამოსავალში აირჩიე ახალი PROJECT/v1, PROJECT/v2 და ა.შ. გამოიყენე მხოლოდ სანდო ლოკალური მონაცემები და გრაფები.

- ვიზუალური შაბლონი შეიცავს ექვს ველს. თითოეული პერსონაჟისთვის საჭიროა ოთხი ხედი, ყველა კადრისთვის პირველი PNG და ბოლო გამოსახულება. არჩეული მოდელი და პარამეტრები ჩაწერე locks-ში. უცნობი seed, LoRA ან style_ref მიუთითე null-ით. მატარებლის მხარეს შეამოწმე რეალური პარამეტრები.
- თითოეული კადრი 5–10 წამია. დრო კადრებშია, ბოლო საზღვარი არ შედის. მიმდინარე fps შეიძლება იყოს 24, 25, 30, 60. სცენის ორი 6-წამიანი კადრი ოთხ 5-წამიან დუბლს მოითხოვს. 5+7 წამს სამი სჭირდება. plan აჩვენებს ალტერნატივას, სცენარს არ ცვლის. გადაამოწმე ყოველი გადასვლა და ბოლო პოზა მოჭრის შემდეგ.
- ერთ კადრში მაქსიმუმ ერთი მოსაუბრეა. მოამზადე ადგილობრივი WAV ფაილები line.local_file და foley.local_file. ხმა უნდა დაეტიოს საკუთარ ფანჯარაში. ხილული ტუჩებისთვის საჭიროა მომზადებული MuseTalk და მისი Python. კადრს მიღმა ხმა mouth-ის დამუშავებას გამოტოვებს. კლონისთვის საჭიროა უფლებების გადამოწმება, consent_id და ცალკე --allow-clone. პროგრამა იღებს უკვე დამზადებულ ჩანაწერს.
- პირადი რეფერენსები და დამტკიცების ჩანაწერები Git-ში არ შეიტანო. აირჩიე მხოლოდ ისეთი მასალა, რომლის გადაცემის უფლებაც გაქვს.

## ადგილობრივი ოპერაციები

```sh
python local_video.py last runs/in.mp4 runs/last.png
python local_video.py edit runs/in.mp4 runs/cut.mp4 --start 0 --seconds 5 --rotate 90 --speeds 1,0.75,1
python local_video.py duck runs/voice.wav runs/music.wav runs/mix.wav
python local_video.py comfy runs/local-graph.json 9 runs/key.png
python local_video.py tts runs/line.txt runs/take.wav --voice af_heart
python local_video.py lips runs/shot.mp4 runs/padded.wav runs/spoken.mp4 --repo PATH_TO_MUSETALK --interpreter PATH_TO_PYTHON
python local_video.py review runs/brief.json runs/key.png --shot 1 --vision-model qwen2.5vl
python local_video.py enhance runs/in.mp4 runs/large.mp4 --brief runs/brief.json --shot 1 --vision-model qwen2.5vl --engine esrgan --source-fps 24 --short-edge 1080
python local_video.py rife runs/in.mp4 runs/smooth.mp4 --source-fps 24 --fps 60
python video.py interpolate runs/in.mp4 runs/cpu.mp4 --fps 30
python production.py render runs/plan.json runs/master.mp4
python production.py scan runs/master.mp4
python video.py encode runs/master.mp4 runs/yt.mp4 --profile master-vertical --mbps 25
python video.py encode runs/master.mp4 runs/web.mp4 --profile meta-web
```

edit ყოფს არჩეულ დროს თანაბარ მონაკვეთებად და სიჩქარეს საფეხურებად ცვლის. --crop W H X Y მოჭრას ბრუნვამდე ასრულებს. duck იღებს სრული სიგრძის დიალოგის ტრეკს პაუზებით. master-wide და master-vertical იყენებს 25 Mbps-ს, meta-web 9 Mbps-ს და 30 fps-ს. H.264/AAC, MP4, სამიზნე ბიტრეიტი. 15–25 MB დამოკიდებულია ხანგრძლივობასა და გამოსახულებაზე. encode ზომებს პროპორციულად არგებს შავი ველებით. კადრის გაფართოებამდე შეამოწმე მასალა. ჩვეულებრივი ზომის ცვლილება არ არის ნეირონული გადიდება.

## Optional local engines
Use separate compatible environments. Check rights, model paths and device support before production.
- [ComfyUI](https://docs.comfy.org/development/comfyui-server/comms_routes) on 8188. Export API-format JSON. Use local core nodes with installed Flux/SDXL checkpoints, ControlNet, masks and SaveImage. Review graph and file paths manually. Only allowlisted node types run. Standalone comfy uses the ready graph. The pipeline's --graph and --node substitute whole-string VFS_PROMPT, VFS_NEGATIVE, VFS_SEED and VFS_INPUT values. Set comfy_input to an existing ComfyUI input image. Up to two local corrections can use the defect codes. With supplied stills a failed review stops for local repair.
- [Ollama](https://docs.ollama.com/capabilities/vision) on 11434. Use an installed local model with vision and [structured outputs](https://docs.ollama.com/capabilities/structured-outputs). The local API must expose vision capability and no remote model. Review output includes a description and correction codes. No cloud fallback.
- [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN-ncnn-vulkan) with realesr-animevideov3 or [Waifu2x](https://github.com/nihui/waifu2x-ncnn-vulkan) with models-cunet. Put binaries on PATH with models beside them. --short-edge 2160 targets 4K for 16:9. [RIFE](https://github.com/nihui/rife-ncnn-vulkan) needs rife-v4.6. If missing, FFmpeg minterpolate runs locally. Process single shots and budget disk space for PNG sequences.
- [Kokoro](https://github.com/hexgrad/kokoro) uses cached English voices in the selected --interpreter. Use the existing Georgian scratch voice or a licensed local WAV for other languages. F5-TTS recordings may be imported. [MuseTalk](https://github.com/TMElyralab/MuseTalk) uses v1.5 weights, an isolated interpreter, FFmpeg on PATH and a simple temporary path. Check the final face, frame count and rights separately.

## Integration contract for the coordinator
No third-party API credentials, vendors or paid subscriptions are configured. Every planning command works without a vendor. Use run only with an operator-approved local bridge. Bind the bridge to the reviewed provider, model, negative-prompt and anchor capabilities, and a strict provider-side spending limit. Reject unsupported settings instead of upgrading. The studio cannot enforce billing at another service.

The run command takes BRIEF REVISION --port PORT --vision-model NAME --approve-drafts N --approve-calls M. N is the exact allowed number of paid 5 s segments. M limits coordinator stage invocations, including local steps, and is not a credit balance. Use --musetalk REPO --interpreter PYTHON for visible dialogue. Review the plan, price and permissions before authorizing. No real example grant is included.

Only POST http://127.0.0.1:PORT/v1/i2v can request a draft. Supply a trusted adapter accepting JSON with id, mode=standard, resolution=720p, seconds=5, width, height, first_frame, optional last_frame, prompt, negative, seed, segment and usable_seconds. Frames are base64 images. The last anchor belongs at usable_seconds. Reply HTTP 200 with {"media":"BASE64_MP4"}. The bridge must treat id as a job identifier and never retry automatically. Raw parts and their review logs stay in drafts/. The assembled clip follows scene_XX_shot_YY_vZ.mp4. Inspect events.jsonl, the local edit plan, SRT, scan and output before approval. A rejected result is evidence only. Never auto-publish.
