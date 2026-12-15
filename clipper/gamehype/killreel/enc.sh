g=$1; n=$2; br=$3; cd /home/claude/w/$g
[ -s ../out/${n}_1080p_master.mp4 ] || ffmpeg -nostdin -v error -y -i full_1080p.mp4 -c:v libx264 -preset fast -b:v 6M -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a copy -movflags +faststart ../out/$n\_1080p_master.mp4


# 2-pass crashes here (MB-tree stats / frame-count mismatch on concat output): use one capped pass, then ffprobe the result.
ffmpeg -nostdin -v error -y -i ../out/${n}_1080p_master.mp4 -vf scale=1280:720 -c:v libx264 -preset veryfast -b:v $br -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart ../out/${n}_720p_GHL.mp4
