/* Tutorial chapter controls; the native video works without JavaScript. */
document.querySelectorAll('[data-video-seek]').forEach(button=>button.addEventListener('click',()=>{
 const video=document.getElementById('full-tutorial-player');
 const seek=()=>{video.currentTime=Number(button.dataset.videoSeek);video.play().catch(()=>{});};
 if(video.readyState>=1)seek();else{video.addEventListener('loadedmetadata',seek,{once:true});video.load();}
 video.scrollIntoView({behavior:'smooth',block:'center'});
}));
