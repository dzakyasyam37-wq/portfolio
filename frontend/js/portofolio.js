const API = "";

function esc(str){
    if (str == null) return "";
    return String(str)
        .replace(/&/g, "&amp;").replace(/</g, "&lt;")
        .replace(/>/g, "&agt;").replace(/"/g, "&quot;");
}

async function renderBio(){
    const el = document.getElementById("bio-output");
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.json();
}

async function renderBio() {
    const el = document.getElementById("bio-output");
    if (!el) return;
    el.innerHTML = `<span class="text-green-600">// loading bio...</span>`;
    try {
        const b = await apiGet("/api/bio");
        el.innerHTML = `
        <p><span class="text-cyan-400">name:</span> ${esc(b.name)}</p>
        <p><span class="text-cyan-400">role:</span> ${esc(b.role)}</p>
        <p class="text-green-500">${esc(b.tagline)}</p>
        <p class="mt-2">${esc(b.description)}</p>
        `;
    } catch (e) {
        el.innerHTML = `<span class="text-yellow-500">// bio unvailable</span>`;
    }
}

async function renderSkill() {
    const el = document.getElementById("skills-output");
    if (!el) return;
    el.innerHTML = `<span class="text-green-600">// scanning skills...</span>`;
    try {
        const skills = await apiGet("/api/skills");

        if(skills.length === 0){
            el.innerHTML = `<span class="text-yellow-500">// no skills registered</span>`;
            return;
        }
        el.innerHTML = skills.map(s => {
            const filled = Math.round(s.level/5);
            const bar = "^".repeat(filled) + "*".repeat(20 - filled);
            return `
                <div class="mb-1">
                    <span class="text-cyan-400">[${esc(s.category)}]</span>
                    ${esc(s.name)}
                    <span class="text-green-500">${bar}</span> ${s.level}%
                    </div>`;
        }).join("");
    } catch (e) {
        el.innerHTML = `<span class="text-red-500>// ERROR: connection failed</span>`;
    }
    
}
async function renderProjects() {
    const el = document.getElementById("projects-output");
    if (!el) return;
    el.innerHTML = `<span class="text-green-600">// fetching projects..</span>`;
    try{
        const projects = await apiGet("/api/projects");

        if (projects.length === 0){
            el.innerHTML = `<span class="text-yellow-500>// no projects found</span>`;
            return;
        }
        el.innerHTML = projects.map(p => `
            <div class="border border-green-800 p-3 mb-3">
                <p class="text-cyan-400">${p.featured ? "*" : ""}${esc(p.title)}</p>
                <p class="text-green-600 text-sm">${esc(p.tech_stack)}</p>
                <p class="mt-1">${esc(p.description)}</p>
                ${p.repo_url ? `<a href="${esc(p.repo_url)}" target="_blank"
                    class="text-cyan-500 hover:underline">[ repo ]</a>` : ""}
                ${p.demo_url ? `<a href="${esc(p.demo_url)}" target="_blank"
                    class="text-cyan-500 hover:underline ml-2">[ demo ]</a>`: ""}
                </div>`).join("");
    }catch (e) {
        el.innerHTML = `<span class="text-red-500">// ERROR: connection failed</span>`;
    }
}

document.addEventListener("DOMContentLoaded", () => {
    renderBio();
    renderSkill();
    renderProjects(); 
});