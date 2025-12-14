document.addEventListener("DOMContentLoaded", function () {

  document.getElementById("pdfForm").addEventListener("submit", function (e) {
    e.preventDefault();
    const formData = new FormData(this);
    const mcqCount = document.getElementById("mcqCount").value;
    formData.append("mcq_count", mcqCount);
    const fileInput = this.querySelector('input[type="file"]');
    const file = fileInput.files[0];

    if (!file) {
      alert("Please select a PDF to upload.");
      return;
    }

    // Add PDF name to PDF list
    const pdfList = document.getElementById("pdfList");
    const button = document.createElement("button");
    button.textContent = file.name;
    button.style.display = "block";
    button.style.marginBottom = "0.5rem";
    button.style.padding = "0.5rem 1rem";
    button.style.border = "none";
    button.style.borderRadius = "6px";
    button.style.background = "#667eea";
    button.style.color = "white";
    button.style.cursor = "pointer";
    button.style.fontWeight = "500";

    button.addEventListener("click", () => {
      fetch(`/pdf_summary/${file.name}`)
      .then(res => res.json())
      .then(data => {
        const summary = data.summary || "No summary available.";
        const modalContent = document.getElementById("pdfSummaryContent");
        modalContent.innerHTML = marked.parse(summary);
        document.getElementById("pdfSummaryModal").style.display = "flex";
      })
      .catch(err => {
        console.error("Error fetching PDF summary:", err);
        alert("Failed to load PDF summary.");
      });
    });


    pdfList.appendChild(button);

    // Get UI elements
    const outputDiv = document.getElementById("output");
    const progressFill = document.getElementById("progressFill");
    const progressBar = document.getElementById("uploadProgress");
    const mcqLoader = document.getElementById("mcqLoader");
    const statusText = document.getElementById("processingStatus");

    // Reset UI
    outputDiv.innerHTML = "";
    statusText.innerHTML = "";
    progressBar.style.display = "block";
    progressFill.style.width = "0%";
    mcqLoader.style.display = "none";

    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/upload_pdf", true);

    xhr.upload.addEventListener("progress", function (e) {
      if (e.lengthComputable) {
        const percentComplete = (e.loaded / e.total) * 100;
        progressFill.style.width = `${percentComplete}%`;
      }
    });

    xhr.onload = function () {
      progressBar.style.display = "none";

      if (xhr.status === 200) {
        const data = JSON.parse(xhr.responseText);

        if (!data.job_id) {
          outputDiv.innerHTML =
            "<p style='color:red;'>Failed to start processing.</p>";
          return;
        }

        mcqLoader.style.display = "block";
        statusText.innerHTML = "Generating MCQs...";

        // Open SSE connection using job_id
        const eventSource = new EventSource(`/progress_stream/${data.job_id}`);

        eventSource.onmessage = function (event) {
          const message = event.data;
          statusText.innerHTML = message;

          const matches = message.match(/Processing chunk (\d+)\/(\d+)/);
          if (matches) {
            const currentChunk = parseInt(matches[1]);
            const totalChunks = parseInt(matches[2]);
            const percent = (currentChunk / totalChunks) * 100;
            progressFill.style.width = `${percent}%`;
          }

          if (message.includes("✅ MCQ generation complete.")) {
            eventSource.close();
            mcqLoader.style.display = "none";
            progressFill.style.width = "100%";
            statusText.innerHTML = "MCQs Generated ✅";

            // Now fetch the generated MCQs via the result API
            fetch(`/result/${data.job_id}`)
              .then((response) => response.json())
              .then((resultData) => {
                outputDiv.innerHTML = "";

                if (resultData.mcqs) {
                  const mcqBlocks = resultData.mcqs.split(/\n{2,}/);

                  mcqBlocks.forEach((block, index) => {

                    if (
                      !block.includes("Q:") ||
                      !block.match(/^[A-D][\.\-\)]\s+/m) ||  // At least one option
                      !block.includes("✅ Correct Answer:") ||
                      !block.includes("Explanation:") ||
                      !block.toLowerCase().includes("difficulty:")
                    ) return;

                    const lines = block.trim().split("\n").filter(line => line.trim() !== "");
                    if (lines.length < 2) return;

                    const question = lines[0];
                    const options = [];
                    let answerLine = "";
                    let explanationLine   = "";
                    let difficultyLine = "";

                    lines.slice(1).forEach(line => {
                      const trimmed = line.trim();
                      if (trimmed.startsWith("✅")) {
                        // ✅ Correct Answer
                        const match = trimmed.match(/✅\s*Correct Answer:\s*(.*)/);
                        if (match) answerLine = match[1].trim();
                      } else if (trimmed.startsWith("Explanation:")) {
                        // 📚 Explanation
                        explanationLine = trimmed.replace("Explanation:", "").trim();
                      } else if (trimmed.toLowerCase().includes("difficulty:")) {
                        const match = trimmed.match(/difficulty:\s*(.*)/i);
                        if (match) difficultyLine = match[1].replace(/\*\*/g, "").trim(); 
                      } else if (/^[A-D][\.\-\)]\s*/.test(trimmed)) {
                        // Regular option
                        options.push(trimmed);
                      }
                    });

                    const mcqContainer = document.createElement("div");
                    mcqContainer.className = "mcq-container";
                    mcqContainer.dataset.correctAnswer = answerLine;
                    console.log(` Storing correct answer: "${answerLine}"`);
                    mcqContainer.dataset.difficulty = difficultyLine;
                    console.log(` Difficulty tagged: "${difficultyLine}"`);
                    mcqContainer.className = "mcq-container";

                    const qEl = document.createElement("p");
                    qEl.style.display = "flex";
                    qEl.style.alignItems = "center";
                    qEl.style.justifyContent = "space-between";

                    const questionText = document.createElement("span");
                    questionText.innerHTML = `<strong>${question}</strong>`;
                    questionText.innerHTML = marked.parseInline(question);

                    const difficultyBadge = document.createElement("span");
                    difficultyBadge.textContent = difficultyLine || "Unknown";
                    difficultyBadge.style.padding = "2px 8px";
                    difficultyBadge.style.fontSize = "0.75rem";
                    difficultyBadge.style.fontWeight = "600";
                    difficultyBadge.style.borderRadius = "12px";
                    difficultyBadge.style.marginLeft = "8px";
                    difficultyBadge.style.textTransform = "capitalize";
                    difficultyBadge.style.color = "#fff";

                    switch (difficultyLine.toLowerCase()) {
                      case "easy":
                        difficultyBadge.style.backgroundColor = "#38a169"; // green
                        break;
                      case "medium":
                        difficultyBadge.style.backgroundColor = "#ecc94b"; // yellow
                        difficultyBadge.style.color = "#2d3748"; // dark text for contrast
                        break;
                      case "hard":
                        difficultyBadge.style.backgroundColor = "#e53e3e"; // red
                        break;
                      default:
                        difficultyBadge.style.backgroundColor = "#718096"; // gray
                        break;
                    }

                    qEl.appendChild(questionText);
                    qEl.appendChild(difficultyBadge);
                    mcqContainer.appendChild(qEl);


                    const optionGroup = document.createElement("div");

                    options.forEach((option, optIdx) => {
                      const optId = `q${index}_opt${optIdx}`;
                      const label = document.createElement("label");
                      label.style.display = "block";

                      const input = document.createElement("input");
                      input.type = "radio";
                      input.name = `question_${index}`;
                      input.value = option;
                      input.id = optId;

                      input.addEventListener("change", () => {
                      // Always show the feedback box
                      feedbackEl.style.display = "block";

                      if (input.value.trim() === answerLine) {
                        // 🎉 Correct
                        feedbackEl.innerHTML = `<strong style="color:green;">✅ Correct answer!</strong>`;
                      } else {
                        // ❌ Wrong – show correct answer + explanation
                        feedbackEl.innerHTML = `
                          <strong style="color:red;">❌ Wrong answer.</strong><br>
                          <span style="color:green;"><strong>✅ Correct:</strong> ${answerLine}</span><br>
                          <em>Explanation: ${explanationLine}</em>
                        `;
                      }
                    });

                      label.appendChild(input);
                      label.appendChild(document.createTextNode(" " + option));
                      optionGroup.appendChild(label);
                    });

                    mcqContainer.appendChild(optionGroup);
                    const feedbackEl = document.createElement("div");
                    feedbackEl.style.display   = "none";
                    feedbackEl.style.marginTop = "10px";
                    mcqContainer.appendChild(feedbackEl);

                    outputDiv.appendChild(mcqContainer);
                
                  });
                } else {
                  outputDiv.innerHTML = "<p>No MCQs generated.</p>";
                }
              })

              .catch((err) => {
                console.error("Fetch error:", err);
                outputDiv.innerHTML =
                  "<p style='color:red;'>Failed to fetch generated MCQs.</p>";
              });
          }
        };

        eventSource.onerror = function () {
          eventSource.close();
          mcqLoader.style.display = "none";
          progressFill.style.width = "100%";
          statusText.innerHTML = "❌ Error generating MCQs.";
        };
      } else {
        progressBar.style.display = "none";
        mcqLoader.style.display = "none";
        statusText.innerHTML = "";
        outputDiv.innerHTML =
          "<p style='color:red;'>Error uploading PDF or starting MCQ generation.</p>";
        console.error("Error:", xhr.statusText);
      }
    };

    xhr.onerror = function () {
      progressBar.style.display = "none";
      mcqLoader.style.display = "none";
      statusText.innerHTML = "";
      outputDiv.innerHTML = "<p style='color:red;'>Error uploading PDF.</p>";
      console.error("XHR Error");
    };

    xhr.send(formData);
  });

  document.getElementById("getScoreBtn").addEventListener("click", function () {
    const mcqBlocks = document.querySelectorAll(".mcq-container");
    let total = 0;
    let correct = 0;

    function normalize(str) {
      return str
        .toLowerCase()
        .replace(/\s+/g, " ")                 // collapse spaces
        .replace(/[^\w\s\.\-]/g, "")          // remove emojis, punctuation
        .trim();
    }

    mcqBlocks.forEach((block, blockIndex) => {
      total += 1;

      const selected = block.querySelector("input[type='radio']:checked");
      const correctAnswer = block.dataset.correctAnswer?.trim() || "";

      if (selected) {
        const selectedAnswer = selected.value.trim();
        console.log(`Q${blockIndex + 1}: Selected = "${selectedAnswer}" | Correct = "${correctAnswer}"`);

        if (normalize(selectedAnswer) === normalize(correctAnswer)) {
          correct += 1;
        } else {
          console.log(`❌ Incorrect match`);
        }
      } else {
        console.log(`Q${blockIndex + 1}: No option selected.`);
      }
    });

    document.getElementById("scoreDisplay").textContent = `Your Score: ${correct} / ${total}`;
  });

  document.getElementById("analyzeDifficultyBtn").addEventListener("click", function () {
    const mcqBlocks = document.querySelectorAll(".mcq-container");
    const difficultyCount = { Easy: 0, Medium: 0, Hard: 0, Unknown: 0 };

    function normalizeDifficulty(str) {
      return str
        .toLowerCase()
        .replace(/\*\*/g, "")       // remove Markdown bold
        .replace(/[^\w]/g, "")      // remove punctuation/spaces
        .trim();
    }

    mcqBlocks.forEach((block, idx) => {
      const raw = block.dataset.difficulty || "";
      const normalized = normalizeDifficulty(raw);

      if (normalized === "easy") {
        difficultyCount.Easy++;
      } else if (normalized === "medium") {
        difficultyCount.Medium++;
      } else if (normalized === "hard") {
        difficultyCount.Hard++;
      } else {
        difficultyCount.Unknown++;
        console.warn(`⚠️ Q${idx + 1} has unknown difficulty:`, raw);
      }
    });

    const total = mcqBlocks.length;
    const statDiv = document.getElementById("difficultyStats");
    statDiv.innerHTML = `
      <h4>📊 Difficulty Distribution:</h4>
      <p>🟢 Easy: ${difficultyCount.Easy}</p>
      <p>🟡 Medium: ${difficultyCount.Medium}</p>
      <p>🔴 Hard: ${difficultyCount.Hard}</p>
      <p>❓ Unknown: ${difficultyCount.Unknown}</p>
      <p><strong>Total Questions:</strong> ${total}</p>
    `;
  });

  document.getElementById("pdfSummaryModal").addEventListener("click", function (e) {
    if (e.target === this) this.style.display = "none";
  });

});

document.getElementById("pdfInput").addEventListener("change", function (e) {
    const file = e.target.files[0];
    const maxSize = 50 * 1024 * 1024; // 50 MB

    if (file && file.size > maxSize) {
        alert("File too large! Maximum size is 50MB.");
        e.target.value = ""; // clear the input
    }
});





