document.addEventListener('DOMContentLoaded', function() {
    // Tab functionality
    const tabs = document.querySelectorAll('.tablinks');
    tabs.forEach(tab => {
        tab.addEventListener('click', (event) => {
            openTab(event, tab.textContent);
        });
    });

    // Default to showing the Profile tab
    document.getElementById("Profile").style.display = "block";

    // --- Profile Tab ---
    const saveProfileBtn = document.getElementById('save-profile');
    if (saveProfileBtn) {
        saveProfileBtn.addEventListener('click', () => {
            const profile = {
                firstName: document.getElementById('first-name').value,
                lastName: document.getElementById('last-name').value,
                email: document.getElementById('email').value,
                phone: document.getElementById('phone').value,
                salary: document.getElementById('salary').value,
                location: document.getElementById('location').value,
            };
            chrome.storage.local.set({ userProfile: profile }, () => {
                alert('Profile saved!');
            });
        });
    }

    // Load profile data
    chrome.storage.local.get('userProfile', (data) => {
        if (data.userProfile) {
            document.getElementById('first-name').value = data.userProfile.firstName || '';
            document.getElementById('last-name').value = data.userProfile.lastName || '';
            document.getElementById('email').value = data.userProfile.email || '';
            document.getElementById('phone').value = data.userProfile.phone || '';
            document.getElementById('salary').value = data.userProfile.salary || '';
            document.getElementById('location').value = data.userProfile.location || '';
        }
    });

    // --- Resume Customizer Tab ---
    const customizeResumeBtn = document.getElementById('customize-resume');
    if (customizeResumeBtn) {
        customizeResumeBtn.addEventListener('click', () => {
            // AI resume customization logic will go here
            alert('Resume customization feature coming soon!');
        });
    }

    const saveApiKeyBtn = document.getElementById('save-api-key');
    if (saveApiKeyBtn) {
        saveApiKeyBtn.addEventListener('click', () => {
            const provider = document.getElementById('api-provider').value;
            const apiKey = document.getElementById('api-key').value;
            chrome.storage.local.set({ [provider + '_apiKey']: apiKey }, () => {
                alert(provider.charAt(0).toUpperCase() + provider.slice(1) + ' API key saved!');
            });
        });
    }

    // --- Job Tracker Tab ---
    const addJobBtn = document.getElementById('add-job');
    if (addJobBtn) {
        addJobBtn.addEventListener('click', () => {
            const job = {
                company: document.getElementById('company-name').value,
                role: document.getElementById('role-title').value,
                status: document.getElementById('job-status').value,
                date: new Date().toLocaleDateString()
            };

            chrome.storage.local.get({ appliedJobs: [] }, (data) => {
                const jobs = data.appliedJobs;
                jobs.push(job);
                chrome.storage.local.set({ appliedJobs: jobs }, () => {
                    alert('Job added!');
                    loadJobs();
                    // Clear input fields
                    document.getElementById('company-name').value = '';
                    document.getElementById('role-title').value = '';
                });
            });
        });
    }

    function loadJobs() {
        chrome.storage.local.get({ appliedJobs: [] }, (data) => {
            const tableBody = document.querySelector('#job-tracker-table tbody');
            tableBody.innerHTML = ''; // Clear existing rows
            data.appliedJobs.forEach(job => {
                const row = tableBody.insertRow();
                row.insertCell(0).textContent = job.company;
                row.insertCell(1).textContent = job.role;
                row.insertCell(2).textContent = job.status;
                row.insertCell(3).textContent = job.date;
            });
        });
    }

    // Load jobs when the popup is opened
    loadJobs();
});

function openTab(evt, tabName) {
    var i, tabcontent, tablinks;
    tabcontent = document.getElementsByClassName("tab-content");
    for (i = 0; i < tabcontent.length; i++) {
        tabcontent[i].style.display = "none";
    }
    tablinks = document.getElementsByClassName("tablinks");
    for (i = 0; i < tablinks.length; i++) {
        tablinks[i].className = tablinks[i].className.replace(" active", "");
    }
    document.getElementById(tabName).style.display = "block";
    evt.currentTarget.className += " active";
}
