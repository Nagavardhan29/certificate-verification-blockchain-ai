document.addEventListener('DOMContentLoaded', () => {
  const page = document.body.getAttribute('data-page');

  // ----- UNIVERSITY REGISTER -----
  if (page === 'university-register') {
    document.getElementById('uniRegisterBtn').addEventListener('click', async () => {
      const university_name = document.getElementById("uni_name").value;
      const university_code = document.getElementById("uni_code").value;
      const password = document.getElementById("password").value;

      try {
        const response = await fetch("/university-register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ university_name, university_code, password })
        });
        const result = await response.json();
        alert(result.message || result.error);
      } catch (err) {
        console.error(err);
        alert("University register failed.");
      }
    });
  }

  // ----- UNIVERSITY LOGIN -----
  else if (page === 'university-login') {
  document.getElementById('uniLoginBtn').addEventListener('click', async () => {
    const university_code = document.getElementById("uni_code").value;
    const password = document.getElementById("password").value;

    try {
      const response = await fetch("/university-login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ university_code, password })
      });
      const result = await response.json();

      if (response.ok && result.redirect) {
        alert(result.message); // optional
        window.location.href = result.redirect;   // ✅ redirect here
      } else {
        alert(result.error || "Login failed");
      }
    } catch (err) {
      console.error(err);
      alert("University login failed.");
    }
  });
}

//------- uploadpage---------//
else if (page === "university-home") {
  // Upload certificate file
  document.getElementById("certUploadForm").addEventListener("submit", async (e) => {
    e.preventDefault();

    const formData = new FormData();
    const fileInput = document.getElementById("certificateFile");
    if (!fileInput.files.length) {
      alert("Please select a file.");
      return;
    }
    formData.append("certificateFile", fileInput.files[0]);

    try {
      const response = await fetch("/upload-certificate", {
        method: "POST",
        body: formData
      });
      const result = await response.json();
      document.getElementById("uploadResponse").textContent = JSON.stringify(result, null, 2);
    } catch (err) {
      console.error(err);
      alert("Failed to upload certificate.");
    }
  });

  // View certificates
  // View certificates
document.getElementById("viewCertBtn").addEventListener("click", async () => {
  try {
    const response = await fetch("/certificates");
    const certs = await response.json();
    const list = document.getElementById("certList");
    list.innerHTML = "";

    certs.forEach(c => {
      const li = document.createElement("li");

      // Create file link
      const link = document.createElement("a");
      link.href = `/uploads/${c.file_name}`;
      link.target = "_blank"; // open in new tab
      link.textContent = c.file_name;

      // Blockchain hash display
      const hashSpan = document.createElement("span");
      hashSpan.textContent = ` | Hash: ${c.tx_hash}`;

      // Optional: Add Download button
      const downloadBtn = document.createElement("a");
      downloadBtn.href = `/uploads/${c.file_name}`;
      downloadBtn.download = c.file_name;
      downloadBtn.textContent = " [Download]";
      downloadBtn.style.marginLeft = "10px";

      li.appendChild(link);
      li.appendChild(hashSpan);
      li.appendChild(downloadBtn);

      list.appendChild(li);
    });
  } catch (err) {
    console.error(err);
    alert("Failed to load certificates.");
  }
});

}

  // ----- VERIFIER REGISTER -----
  else if (page === 'verifier-register') {
    document.getElementById('verifierRegisterBtn').addEventListener('click', async () => {
      const name = document.getElementById("name").value;
      const email = document.getElementById("email").value;
      const password = document.getElementById("password").value;

      try {
        const response = await fetch("/verifier-register", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ name, email, password })
        });
        const result = await response.json();
        alert(result.message || result.error);
      } catch (err) {
        console.error(err);
        alert("Verifier register failed.");
      }
    });
  }
// -------veification page---------
// ------- verification page ---------
else if (page === "verifier-home") {
    document.getElementById("verifyForm").addEventListener("submit", async (e) => {
        e.preventDefault();

        const fileInput = document.getElementById("certificateFile");
        const resultDiv = document.getElementById("verifyResult");

        resultDiv.innerHTML = ""; // clear previous result

        if (!fileInput.files.length) {
            alert("Please select a file to verify.");
            return;
        }

        const formData = new FormData();
        formData.append("certificateFile", fileInput.files[0]);

        try {
            const response = await fetch("/verify-certificate", {
                method: "POST",
                body: formData
            });

            const result = await response.json();

            // -------- CREATE RESULT BOX --------
            const box = document.createElement("div");
            box.classList.add("result-box");

            if (result.verdict === "real") {
                box.classList.add("result-real");
            } else {
                box.classList.add("result-fake");
            }

            const verdict = document.createElement("div");
            verdict.classList.add("result-title");
            verdict.textContent = "VERDICT: " + result.verdict.toUpperCase();

            const reason = document.createElement("div");
            reason.classList.add("result-reason");
            reason.textContent = result.reason || "No reason available";

            box.appendChild(verdict);
            box.appendChild(reason);
            resultDiv.appendChild(box);

        } catch (err) {
            console.error(err);
            alert("Verification failed.");
        }
    });
}



 // ----- VERIFIER LOGIN -----
else if (page === 'verifier-login') {
  document.getElementById('verifierLoginBtn').addEventListener('click', async () => {
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {
      const response = await fetch("/verifier-login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
      const result = await response.json();

      if (response.ok && result.redirect) {
        alert(result.message);              // "Verifier login successful"
        window.location.href = result.redirect;   // 👉 go to /verifier-home
      } else {
        alert(result.error || "Login failed");
      }
    } catch (err) {
      console.error(err);
      alert("Verifier login failed.");
    }
  });
}

});
