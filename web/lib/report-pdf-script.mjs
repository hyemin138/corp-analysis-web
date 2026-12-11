// Inserted only after report initialization. No PDF/data values are embedded here.
export const pdfActions = String.raw`document.querySelectorAll('[data-tgl-report]').forEach(a=>{
 a.href='/api/dashboard-report/pdf';
 if(!a.hasAttribute('download'))return;
 a.addEventListener('click',async e=>{
  e.preventDefault();if(a.dataset.pending)return;a.dataset.pending='1';
  const old=document.getElementById('tw-pdf-error');if(old)old.remove();
  try{
   const controller=new AbortController();const headerTimer=setTimeout(()=>controller.abort(),15000);let response;
   try{response=await fetch('/api/dashboard-report/pdf',{credentials:'same-origin',cache:'no-store',headers:{Accept:'application/pdf'},signal:controller.signal});}finally{clearTimeout(headerTimer);}
   if(!response.ok||!response.headers.get('content-type')?.includes('application/pdf')){
    const status=response.status;const box=document.createElement('p');box.id='tw-pdf-error';box.role='alert';
    box.textContent=status===401?'PDF를 내려받으려면 다시 로그인해 주세요. ':status===403?'PDF 접근 권한이 없습니다. ':status===429?'인증 요청이 잠시 제한됐습니다. 잠시 후 다시 시도해 주세요. ':'인증 서버 또는 네트워크 오류입니다. 잠시 후 다운로드를 다시 눌러 주세요. ';
    if(status===401){const login=document.createElement('a');login.href='/auth/login?next=/protected/a';login.target='_top';login.textContent='다시 로그인';box.append(login);}
    a.parentElement.append(box);return;
   }
   const blob=await response.blob();const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=a.download||'연구보고서.pdf';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);
  }catch{
   const box=document.createElement('p');box.id='tw-pdf-error';box.role='alert';box.textContent='네트워크에 연결하지 못했습니다. 로그인 상태는 유지됩니다. 연결 후 다운로드를 다시 눌러 주세요.';a.parentElement.append(box);
  }finally{delete a.dataset.pending;}
 });
});`;
