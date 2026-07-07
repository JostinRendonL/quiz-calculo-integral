/**
 * Quiz de Área Bajo/Entre Curvas
 * Frontend: selección de nivel -> pregunta (gráfica + opción múltiple) -> feedback -> puntaje final.
 */

document.addEventListener('DOMContentLoaded', () => {
    function formatNum(val, decimals = 4) {
        if (val === null || val === undefined) return '';
        const num = parseFloat(val);
        if (isNaN(num)) return val.toString();
        if (Number.isInteger(num)) return num.toString();
        return parseFloat(num.toFixed(decimals)).toString();
    }

    // ==================== DOM REFERENCES ====================
    const screenLevelSelect = document.getElementById('screen-level-select');
    const screenQuiz = document.getElementById('screen-quiz');
    const screenScore = document.getElementById('screen-score');

    const levelCards = document.querySelectorAll('.level-card');

    const progressText = document.getElementById('quiz-progress-text');
    const scoreText = document.getElementById('quiz-score-text');
    const chartCard = document.getElementById('chart-card');
    const quizTop = document.getElementById('quiz-top');
    const questionStatement = document.getElementById('question-statement');
    const optionsContainer = document.getElementById('options-container');
    const feedbackBanner = document.getElementById('feedback-banner');
    const feedbackText = document.getElementById('feedback-text');
    const explanationCard = document.getElementById('explanation-card');
    const stepsContainer = document.getElementById('steps-container');
    const btnNextQuestion = document.getElementById('btn-next-question');

    const scoreFinal = document.getElementById('score-final');
    const scoreMessage = document.getElementById('score-message');
    const btnRestart = document.getElementById('btn-restart');
    const btnExitQuiz = document.getElementById('btn-exit-quiz');

    const QUESTION_COUNTS = { facil: 10, medio: 10, dificil: 9, mixto: 12, bonus: 8 };

    // ==================== STATE ====================
    let currentLevel = null;
    let questions = [];
    let currentIndex = 0;
    let score = 0;
    let answered = false;

    // ==================== SCREEN NAVIGATION ====================
    function showScreen(el) {
        [screenLevelSelect, screenQuiz, screenScore].forEach(s => s.classList.add('hidden'));
        el.classList.remove('hidden');
    }

    levelCards.forEach(card => {
        card.addEventListener('click', () => startLevel(card.getAttribute('data-level')));
    });

    btnRestart.addEventListener('click', () => showScreen(screenLevelSelect));
    btnExitQuiz.addEventListener('click', () => {
        const hasProgress = currentIndex > 0 || answered;
        if (!hasProgress || confirm('¿Seguro que quieres salir del quiz? Perderás tu progreso.')) {
            showScreen(screenLevelSelect);
        }
    });
    btnNextQuestion.addEventListener('click', () => {
        currentIndex += 1;
        loadQuestion();
    });

    // ==================== QUIZ FLOW ====================
    function startLevel(level) {
        currentLevel = level;
        score = 0;
        currentIndex = 0;
        questions = [];

        const count = QUESTION_COUNTS[level] || 10;

        fetch(`/api/quiz/questions?level=${encodeURIComponent(level)}&count=${count}`)
            .then(handleResponse)
            .then(data => {
                questions = data.questions;
                showScreen(screenQuiz);
                loadQuestion();
            })
            .catch(err => alert('No se pudieron cargar las preguntas: ' + err.message));
    }

    function loadQuestion() {
        if (currentIndex >= questions.length) {
            showScore();
            return;
        }

        answered = false;
        const q = questions[currentIndex];
        window.__currentQuestionId = q.id;

        progressText.textContent = `Pregunta ${currentIndex + 1} / ${questions.length}`;
        scoreText.textContent = `Puntaje: ${score}`;

        feedbackBanner.classList.add('hidden');
        explanationCard.classList.add('hidden');
        btnNextQuestion.classList.add('hidden');
        stepsContainer.innerHTML = '';

        if (q.type === 'graph') {
            chartCard.classList.remove('hidden');
            quizTop.classList.remove('single');
            questionStatement.innerHTML = `$$${q.statement_latex}$$`;
            drawChart(q.axis, q.plot_data, q.f_latex, q.g_latex, null);
        } else {
            chartCard.classList.add('hidden');
            quizTop.classList.add('single');
            questionStatement.innerHTML = q.question;
        }

        renderOptions(q);

        if (window.MathJax && window.MathJax.typesetPromise) {
            MathJax.typesetPromise([questionStatement]).catch(() => {});
        }
    }

    function renderOptions(q) {
        optionsContainer.innerHTML = '';
        q.options.forEach(opt => {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'option-btn tex2jax_process';
            btn.dataset.value = String(opt.value);
            btn.innerHTML = q.type === 'graph' ? `${opt.label} u²` : opt.label;
            btn.addEventListener('click', () => selectOption(opt.value, btn));
            optionsContainer.appendChild(btn);
        });

        if (window.MathJax && window.MathJax.typesetPromise) {
            MathJax.typesetPromise([optionsContainer]).catch(() => {});
        }
    }

    function selectOption(selectedValue, btnEl) {
        if (answered) return;
        answered = true;

        const q = questions[currentIndex];
        const allOptionBtns = Array.from(optionsContainer.querySelectorAll('.option-btn'));
        allOptionBtns.forEach(b => b.classList.add('disabled'));
        btnEl.classList.add('selected');

        fetch('/api/quiz/check', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question_id: q.id, selected_value: selectedValue })
        })
            .then(handleResponse)
            .then(result => {
                if (result.correct) {
                    score += 1;
                    scoreText.textContent = `Puntaje: ${score}`;
                    btnEl.classList.add('correct');
                    feedbackText.innerHTML = '¡Correcto! ' + (q.type === 'graph' ? `El área es ${formatNum(result.correct_value)} u².` : '');
                    feedbackBanner.classList.remove('incorrect');
                    feedbackBanner.classList.add('correct');
                } else {
                    btnEl.classList.add('incorrect');
                    const correctBtn = allOptionBtns.find(b => b.dataset.value === String(result.correct_value));
                    if (correctBtn) correctBtn.classList.add('correct');
                    feedbackText.innerHTML = 'Incorrecto. ' + (q.type === 'graph' ? `La respuesta correcta era ${formatNum(result.correct_value)} u².` : `La respuesta correcta era: ${result.correct_label}`);
                    feedbackBanner.classList.remove('correct');
                    feedbackBanner.classList.add('incorrect');
                }
                feedbackBanner.classList.remove('hidden');

                if (q.type === 'graph') {
                    drawChart(result.axis, q.plot_data, result.f_latex, result.g_latex, result.sub_intervals);
                    buildStepByStep(result);
                } else {
                    stepsContainer.appendChild(createStep(1, 'Explicación', result.explanation));
                }
                explanationCard.classList.remove('hidden');

                if (window.MathJax && window.MathJax.typesetPromise) {
                    MathJax.typesetPromise([feedbackBanner, stepsContainer]).catch(() => {});
                }

                btnNextQuestion.classList.remove('hidden');
            })
            .catch(err => alert('Error al validar la respuesta: ' + err.message));
    }

    function showScore() {
        showScreen(screenScore);
        scoreFinal.textContent = `${score} / ${questions.length}`;
        const ratio = questions.length ? score / questions.length : 0;
        if (ratio >= 0.8) {
            scoreMessage.textContent = '¡Excelente dominio del tema!';
        } else if (ratio >= 0.5) {
            scoreMessage.textContent = 'Bien, pero repasa el procedimiento paso a paso de las que fallaste.';
        } else {
            scoreMessage.textContent = 'Vale la pena repasar el tema antes de seguir practicando.';
        }
    }

    function handleResponse(response) {
        if (!response.ok) {
            return response.json().then(errData => {
                throw new Error(errData.error || 'Error en el servidor.');
            });
        }
        return response.json();
    }

    // ==================== STEP BY STEP ====================

    function buildStepByStep(result) {
        stepsContainer.innerHTML = '';
        const v = result.axis || 'x';
        const diffVar = `\\mathrm{d}${v}`;
        const subIntervals = result.sub_intervals || [];

        let setupText = '';
        if (subIntervals.length <= 1) {
            const si = subIntervals[0];
            setupText = si ? `
                En todo el intervalo, <strong>${si.above_label}</strong>, entonces planteamos:<br><br>
                <div class="math-box">
                    $A = \\displaystyle\\int_{${formatNum(si.start)}}^{${formatNum(si.end)}} \\left(${si.integrand_latex}\\right) ${diffVar}$
                </div>
            ` : '';
        } else {
            setupText = `Las curvas se cruzan dentro del intervalo, así que dividimos en <strong>${subIntervals.length} regiones</strong>:<br><br>`;
            subIntervals.forEach((si, i) => {
                setupText += `
                    <strong>Región ${i + 1}:</strong> $[${formatNum(si.start)},\\, ${formatNum(si.end)}]$ — ${si.above_label}<br>
                    <div class="math-box math-box-sm">
                        $\\displaystyle\\int_{${formatNum(si.start)}}^{${formatNum(si.end)}} \\left(${si.integrand_latex}\\right) ${diffVar}$
                    </div>
                `;
            });
        }
        stepsContainer.appendChild(createStep(1, 'Planteamiento de la integral', setupText));

        let antiderivText = '';
        subIntervals.forEach((si, i) => {
            if (si.has_exact && si.antiderivative_latex) {
                const regionLabel = subIntervals.length > 1 ? `<strong>Región ${i + 1}:</strong><br>` : '';
                antiderivText += `
                    ${regionLabel}
                    Encontramos la antiderivada del integrando:<br>
                    <div class="math-box math-box-accent">
                        $F(${v}) = ${si.antiderivative_latex}$
                    </div>
                `;
            } else {
                antiderivText += `No se encontró una antiderivada simbólica simple para esta región.<br>`;
            }
        });
        stepsContainer.appendChild(createStep(2, 'Antiderivada (integral indefinida)', antiderivText));

        let evalText = '';
        subIntervals.forEach((si, i) => {
            if (si.has_exact && si.eval_at_b_latex && si.eval_at_a_latex) {
                const regionLabel = subIntervals.length > 1 ? `<strong>Región ${i + 1}:</strong><br>` : '';
                evalText += `
                    ${regionLabel}
                    Sustituimos los límites superior e inferior en la antiderivada y restamos:<br>
                    <div class="math-box math-box-sm">
                        $= \\left(${si.eval_at_b_plugin_latex}\\right) - \\left(${si.eval_at_a_plugin_latex}\\right)$
                    </div>
                    <div class="math-box math-box-sm">
                        $= \\left(${si.eval_at_b_latex}\\right) - \\left(${si.eval_at_a_latex}\\right) = ${si.exact_area_latex}$
                    </div>
                    <div style="text-align:center; color: var(--text-muted); font-size: 0.78rem; margin-top: 0.2rem;">
                        ≈ ${formatNum(si.exact_area_decimal)} u²
                    </div>
                    <br>
                `;
            } else {
                evalText += `Área de la región ${i + 1} (numérica): <strong>${formatNum(si.exact_area_decimal)} u²</strong><br>`;
            }
        });
        stepsContainer.appendChild(createStep(3, 'Sustituir los límites: F(b) − F(a)', evalText));

        let resultText = '';
        if (subIntervals.length > 1) {
            resultText += `Sumamos las áreas de todas las regiones:<br><br>`;
            const parts = subIntervals.map(si => `${formatNum(si.exact_area_decimal)}`);
            resultText += `$A = ${parts.join(' + ')}$<br><br>`;
        }
        resultText += `
            <div class="math-box math-box-accent" style="padding: 0.75rem;">
                <span style="font-size: 1.1rem;">$\\boxed{A = ${result.exact_area_latex} \\approx ${formatNum(result.correct_value)} \\text{ u}^2}$</span>
            </div>
        `;
        stepsContainer.appendChild(createStep(4, 'Resultado final', resultText));
    }

    function createStep(num, title, content) {
        const el = document.createElement('div');
        el.className = 'step-item';
        el.innerHTML = `
            <div class="step-header">
                <span class="step-num">${num}</span>
                <span class="step-title">${title}</span>
            </div>
            <div class="step-content tex2jax_process">${content}</div>
        `;
        return el;
    }

    // ==================== PLOTLY CHART ====================

    function drawChart(axis, pd, fLatex, gLatex, subIntervals) {
        const isY = axis === 'y';
        const gIsZero = gLatex === '0';
        const traces = [];

        let traceF, traceG;
        if (isY) {
            traceF = {
                x: pd.x_f, y: pd.y, mode: 'lines', name: 'x = f(y)',
                line: { color: '#2563eb', width: 3, shape: 'spline' },
                hovertemplate: '<b>f(y)</b><br>x: %{x:.4f}<br>y: %{y:.4f}<extra></extra>', type: 'scatter'
            };
            traceG = {
                x: pd.x_g, y: pd.y, mode: 'lines', name: gIsZero ? 'Eje Y (x=0)' : 'x = g(y)',
                line: { color: '#ea580c', width: 3, shape: 'spline' },
                hovertemplate: '<b>g(y)</b><br>x: %{x:.4f}<br>y: %{y:.4f}<extra></extra>', type: 'scatter'
            };
        } else {
            traceF = {
                x: pd.x, y: pd.y_f, mode: 'lines', name: 'y = f(x)',
                line: { color: '#2563eb', width: 3, shape: 'spline' },
                hovertemplate: '<b>f(x)</b><br>x: %{x:.4f}<br>y: %{y:.4f}<extra></extra>', type: 'scatter'
            };
            traceG = {
                x: pd.x, y: pd.y_g, mode: 'lines', name: gIsZero ? 'Eje X (y=0)' : 'y = g(x)',
                line: { color: '#ea580c', width: 3, shape: 'spline' },
                hovertemplate: '<b>g(x)</b><br>x: %{x:.4f}<br>y: %{y:.4f}<extra></extra>', type: 'scatter'
            };
        }
        traces.push(traceF, traceG);

        if (subIntervals) {
            subIntervals.forEach((si, index) => {
                if (isY) {
                    const subY = [], subXF = [], subXG = [];
                    for (let i = 0; i < pd.y.length; i++) {
                        if (pd.y[i] >= si.start - 1e-4 && pd.y[i] <= si.end + 1e-4) {
                            subY.push(pd.y[i]); subXF.push(pd.x_f[i]); subXG.push(pd.x_g[i]);
                        }
                    }
                    const isFAbove = si.above === 'f(y)';
                    const fillCol = isFAbove ? 'rgba(37, 99, 235, 0.16)' : 'rgba(234, 88, 12, 0.16)';
                    traces.push({ x: isFAbove ? subXG : subXF, y: subY, mode: 'lines', line: { color: 'transparent', width: 0 }, hoverinfo: 'skip', showlegend: false, type: 'scatter' });
                    traces.push({
                        x: isFAbove ? subXF : subXG, y: subY, mode: 'lines', fill: 'tonextx', fillcolor: fillCol,
                        line: { color: 'transparent', width: 0 }, name: `Región ${index + 1}`,
                        text: `Área: ${formatNum(si.exact_area_decimal, 4)}`,
                        hovertemplate: `<b>Región ${index + 1}</b><br>%{text}<extra></extra>`, type: 'scatter'
                    });
                } else {
                    const subX = [], subYF = [], subYG = [];
                    for (let i = 0; i < pd.x.length; i++) {
                        if (pd.x[i] >= si.start - 1e-4 && pd.x[i] <= si.end + 1e-4) {
                            subX.push(pd.x[i]); subYF.push(pd.y_f[i]); subYG.push(pd.y_g[i]);
                        }
                    }
                    const isFAbove = si.above === 'f(x)';
                    const fillCol = isFAbove ? 'rgba(37, 99, 235, 0.16)' : 'rgba(234, 88, 12, 0.16)';
                    traces.push({ x: subX, y: isFAbove ? subYG : subYF, mode: 'lines', line: { color: 'transparent', width: 0 }, hoverinfo: 'skip', showlegend: false, type: 'scatter' });
                    traces.push({
                        x: subX, y: isFAbove ? subYF : subYG, mode: 'lines', fill: 'tonexty', fillcolor: fillCol,
                        line: { color: 'transparent', width: 0 }, name: `Región ${index + 1}`,
                        text: `Área: ${formatNum(si.exact_area_decimal, 4)}`,
                        hovertemplate: `<b>Región ${index + 1}</b><br>%{text}<extra></extra>`, type: 'scatter'
                    });
                }
            });
        }

        if (pd.intersections && pd.intersections.length > 0) {
            traces.push({
                x: pd.intersections.map(pt => pt.x), y: pd.intersections.map(pt => pt.y),
                mode: 'markers', name: 'Cruces',
                marker: { color: '#16a34a', size: 10, symbol: 'diamond', line: { color: '#ffffff', width: 2 } },
                hovertemplate: '<b>Intersección</b><br>x: %{x:.4f}<br>y: %{y:.4f}<extra></extra>', type: 'scatter'
            });
        }

        const shapes = [];
        const annotations = [];
        const hasLimits = pd.a_limit !== undefined && pd.b_limit !== undefined;

        if (hasLimits) {
            if (isY) {
                shapes.push(
                    { type: 'line', x0: 0, y0: pd.a_limit, x1: 1, y1: pd.a_limit, xref: 'paper', yref: 'y', line: { color: 'rgba(34, 197, 94, 0.4)', width: 1.5, dash: 'dot' } },
                    { type: 'line', x0: 0, y0: pd.b_limit, x1: 1, y1: pd.b_limit, xref: 'paper', yref: 'y', line: { color: 'rgba(34, 197, 94, 0.4)', width: 1.5, dash: 'dot' } }
                );
                annotations.push(
                    { y: pd.a_limit, x: 0.98, xref: 'paper', yref: 'y', text: `c = ${formatNum(pd.a_limit, 2)}`, showarrow: false, font: { size: 10, color: '#22c55e', family: 'JetBrains Mono' }, bgcolor: 'rgba(255, 255, 255, 0.92)', borderpad: 4, yshift: 10 },
                    { y: pd.b_limit, x: 0.98, xref: 'paper', yref: 'y', text: `d = ${formatNum(pd.b_limit, 2)}`, showarrow: false, font: { size: 10, color: '#22c55e', family: 'JetBrains Mono' }, bgcolor: 'rgba(255, 255, 255, 0.92)', borderpad: 4, yshift: 10 }
                );
            } else {
                shapes.push(
                    { type: 'line', x0: pd.a_limit, y0: 0, x1: pd.a_limit, y1: 1, yref: 'paper', line: { color: 'rgba(34, 197, 94, 0.4)', width: 1.5, dash: 'dot' } },
                    { type: 'line', x0: pd.b_limit, y0: 0, x1: pd.b_limit, y1: 1, yref: 'paper', line: { color: 'rgba(34, 197, 94, 0.4)', width: 1.5, dash: 'dot' } }
                );
                annotations.push(
                    { x: pd.a_limit, y: 1, xref: 'x', yref: 'paper', text: `a = ${formatNum(pd.a_limit, 2)}`, showarrow: false, font: { size: 10, color: '#22c55e', family: 'JetBrains Mono' }, bgcolor: 'rgba(255, 255, 255, 0.92)', borderpad: 4, yshift: 10 },
                    { x: pd.b_limit, y: 1, xref: 'x', yref: 'paper', text: `b = ${formatNum(pd.b_limit, 2)}`, showarrow: false, font: { size: 10, color: '#22c55e', family: 'JetBrains Mono' }, bgcolor: 'rgba(255, 255, 255, 0.92)', borderpad: 4, yshift: 10 }
                );
            }
        }

        const layout = {
            paper_bgcolor: 'rgba(0, 0, 0, 0)',
            plot_bgcolor: 'rgba(0, 0, 0, 0)',
            font: { family: 'Inter, sans-serif', color: '#475569', size: 12 },
            xaxis: {
                gridcolor: 'rgba(15, 23, 42, 0.08)', gridwidth: 1,
                zerolinecolor: 'rgba(15, 23, 42, 0.28)', zerolinewidth: 1.5,
                title: { text: isY ? 'x (valor de función)' : 'x (eje de límites)', font: { size: 12, color: '#475569' } },
                tickfont: { family: 'JetBrains Mono, monospace', size: 10 },
                showgrid: true,
            },
            yaxis: {
                gridcolor: 'rgba(15, 23, 42, 0.08)', gridwidth: 1,
                zerolinecolor: 'rgba(15, 23, 42, 0.28)', zerolinewidth: 1.5,
                title: { text: isY ? 'y (eje de límites)' : 'y (valor de función)', font: { size: 12, color: '#475569' } },
                tickfont: { family: 'JetBrains Mono, monospace', size: 10 },
                showgrid: true,
                scaleanchor: 'x', scaleratio: 1,
            },
            margin: { t: 20, r: 20, b: 50, l: 50 },
            hovermode: 'closest',
            dragmode: 'pan',
            legend: {
                orientation: 'h', yanchor: 'bottom', y: 1.03, xanchor: 'center', x: 0.5,
                font: { size: 11 },
                bgcolor: 'rgba(255, 255, 255, 0.9)',
                bordercolor: 'rgba(15, 23, 42, 0.1)', borderwidth: 1
            },
            shapes: shapes,
            annotations: annotations
        };

        // En pantallas pequeñas (celulares) la gráfica se vuelve estática para
        // no capturar el gesto de arrastre y dejar que la página se desplace normal.
        const isSmallScreen = window.matchMedia('(max-width: 700px)').matches;
        Plotly.newPlot('plotly-chart', traces, layout, {
            responsive: true,
            displaylogo: false,
            displayModeBar: false,
            scrollZoom: !isSmallScreen,
            staticPlot: isSmallScreen,
        });
    }
});
