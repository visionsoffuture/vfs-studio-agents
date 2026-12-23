# VFS Studio Agents

სტუდიის საერთო სამუშაო ინსტრუმენტები · 14 Codex აგენტი · 30 სქილი · Python 3.11+

## დაწყება
VS Code-ში გახსენი რეპოზიტორიის ძირითადი საქაღალდე. Codex-ის ჩატში ჩასვი:

```text
$vfs-studio გამოიყენე სტუდიის აგენტები. დაგეგმე 15-წამიანი ქართული ვიდეო მეგობარზე, რომელიც ყოველთვის ადგილს გინახავს. გააკეთე ხუთი სხვადასხვა დასაწყისი და ერთი ფინალი. შეამოწმე უწყვეტობა და გახმოვანების დრო. მომზადებული მასალა შეინახე runs/friend/v1-ში. არ გამოაქვეყნო.
```

სცენარის პირველი ორი წამი შეამოწმე ხუთი რეაქციით — A საკუთარი თავის ამოცნობა, B მეგობრის გახსენება, C ზუსტი დეტალი, D მისაბაძი ქცევა, E გაზიარების სურვილი. დანარჩენი მონაკვეთი შეინარჩუნე.

| აგენტი | სქილები |
|---|---|
| vfs_observer | $vfs-observation |
| vfs_director | $vfs-emotion |
| vfs_writer | $vfs-hooks |
| vfs_growth | $vfs-series |
| vfs_critic | $vfs-review |
| vfs_analyst | $vfs-testing |
| vfs_continuity | $vfs-identity · $vfs-props · $vfs-match |
| vfs_prompt | $vfs-references · $vfs-blocking · $vfs-preflight |
| vfs_voice | $vfs-casting · $vfs-georgian · $vfs-record |
| vfs_sync | $vfs-lips · $vfs-timing · $vfs-alignment |
| vfs_editor | $vfs-assembly · $vfs-repair · $vfs-effects |
| vfs_sound | $vfs-mix · $vfs-foley · $vfs-silence |
| vfs_captions | $vfs-subtitles · $vfs-typography |
| vfs_qc | $vfs-video-qc · $vfs-release · $vfs-learning |

კოორდინაცია — $vfs-studio. სხვა აგენტებისთვის იხილე [JSON v1](AGENTS.md), [პრევენციის გზამკვლევი](docs/lessons.md) და შესაბამისი SKILL.md. ყოველ ახალ პროექტში თავიდან განსაზღვრე ენა, ასაკი, ხანგრძლივობა, პერსონაჟები და ნებადართული მასალა.

## ტერმინალი
```sh
python -m pip install -r requirements.txt
python -m unittest -v
python studio.py check examples/demo
python studio.py report examples/demo.csv
python production.py lint examples/plan.json
```

გამოიყენე სისტემური FFmpeg ან imageio-ffmpeg. სატესტო CSV გამოგონილია. რეალურ მონაცემებში გამოიყენე measured და ერთი ანგარიშის, პლატფორმის, ტესტისა და დაკვირვების პერიოდის A–E რიგები. შედეგები ყოველ 1000 ნახვაზეა. შეფასება აღწერითია. 14-ვე აგენტის შედეგების სტრუქტურისთვის გამოიყენე python studio.py team runs/friend/v1.

## მონტაჟი და გახმოვანება
გადაიტანე examples/plan.json პირად runs საქაღალდეში. მოარგე მონაცემები საკუთარ კადრებს. დაურთე a.mp4, b.mp4 და voice.wav ან მიუთითე რეალური სახელები. მედია მაგალითს არ მოყვება. ყველა დრო კადრებშია, ბოლო საზღვარი არ შედის. in ითვლება არჩეულ FPS-ზე. gain დეციბელებშია. WAV-ის ხანგრძლივობაში სიჩუმეც შედის. გახმოვანების ფაილს actor და until სჭირდება. ფონური მუსიკა და ეფექტები ცალკე შეიტანე actor-ის გარეშე. საწყისი ვიდეოს აუდიო არ გადმოდის.
```sh
python production.py lint runs/plan.json
python production.py render runs/plan.json runs/cut.mp4
python production.py srt runs/plan.json runs/cut.srt
python production.py scan runs/cut.mp4
```

გამოსავალს ყოველთვის ახალი სახელი მიეცი. scan ამოწმებს გაშავებას, გაყინვას, სიჩუმესა და ხმამაღლობას. გადაამოწმე ნიშნულები კონტექსტში. სახის, ფიზიკის, ტუჩებისა და ტიპოგრაფიის შემოწმებას ადამიანური ან ვიზუალური შეფასება სჭირდება. სინქრონის საწყისი ტოლერანტობა ორი კადრია. mouth ნიშნავს ხელით მონიშნულ ფანჯარას. სტატიკური განათების ეფექტები და სხვა რემონტი დაგეგმე სქილებით, შეიტანე დამუშავებული კლიპი მონტაჟში.

Windows-ზე საცდელი სინთეზი მხოლოდ უკვე დაყენებული შესაბამისი ხმისთვის:
```sh
python production.py speak en-US "Microsoft David Desktop" runs/line.txt runs/line.wav
```
ქართული ხმის უქონლობისას მიაწოდე ქართული ჩანაწერი. შეფერხებისას სინთეზის ლიმიტია 30 წამი. გამოყენებამდე გადაამოწმე ხმის უფლება. აქტივები, პირადი ისტორიები და გასაღებები საჯარო Git-ში არ შეიტანო.

## ქართული და ინგლისური საცდელი ხმა
ოფლაინ eSpeak NG ქმნის სინთეზურ მონახაზს. ჩაწერე ტექსტი UTF-8 ფორმატში. runs საქაღალდეში თითო დუბლისთვის ახალი ფაილი აირჩიე.
```sh
python -m pip install -r requirements-voice.txt
python scratch_voice.py ka runs/ka.txt runs/ka.wav
python scratch_voice.py en-us runs/en.txt runs/en.wav
```
ხმის ხანგრძლივობა მიახლოებით დაგეგმვაში დაგეხმარება. საბოლოო მსახიობის ჩანაწერი თავიდან გაზომე. eSpeak NG და ხმები ცალკე დამოკიდებულებებია. დისტრიბუციამდე გაეცანი მათ ლიცენზიებს.
