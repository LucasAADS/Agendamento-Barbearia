document.addEventListener('DOMContentLoaded', function() {
    const dataInput = document.getElementById('data');
    const barbeiroSelect = document.getElementById('barbeiro');
    const horaSelect = document.getElementById('hora');

    if (!dataInput || !barbeiroSelect || !horaSelect) {
        console.error("Erro: Elementos do formulário não encontrados.");
        return;
    }
    
    function buscarHorarios() {
        // O valor é AAAA-MM-DD, perfeito para o Python
        const data_flask_format = dataInput.value; 
        const barbeiro_id = barbeiroSelect.value;
        
        // *VERIFICAÇÃO APRIMORADA:* Verifica se ambos estão selecionados e preenchidos
        if (!data_flask_format || !barbeiro_id || barbeiro_id === "") {
            // Se faltar informação, limpa o select de horários e exibe a instrução
            horaSelect.innerHTML = '<option value="" disabled selected>Selecione uma data e um barbeiro</option>';
            return;
        }

        // Limpa e mostra um estado de carregamento
        horaSelect.innerHTML = '<option value="" disabled selected>Carregando horários...</option>';
        
        fetch('/api/disponibilidade', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            // Envia data (AAAA-MM-DD) e o ID do barbeiro (string)
            body: JSON.stringify({ data: data_flask_format, barbeiro_id: barbeiro_id }),
        })
        .then(response => {
             // Lida com erros HTTP
             if (!response.ok) { 
                 return response.json().then(data => { throw new Error(data.erro || `Erro HTTP ${response.status}: Falha ao buscar disponibilidade.`); });
             }
            return response.json();
        })
        .then(data => {
            horaSelect.innerHTML = ''; 

            if (data.disponiveis && data.disponiveis.length === 0) {
                horaSelect.innerHTML = '<option value="" disabled selected>Nenhum horário disponível</option>';
            } else if (data.disponiveis) {
                // Adiciona uma opção de placeholder que é removida se houver horários
                const placeholder = document.createElement('option');
                placeholder.value = "";
                placeholder.textContent = "Selecione um horário";
                placeholder.disabled = true;
                placeholder.selected = true;
                horaSelect.appendChild(placeholder);
                
                data.disponiveis.forEach(hora => {
                    const option = document.createElement('option');
                    option.value = hora;
                    option.textContent = hora;
                    horaSelect.appendChild(option);
                });
            }
        })
        .catch(error => {
            console.error('Erro ao buscar horários:', error);
            // Exibe o erro de forma clara para o usuário
            horaSelect.innerHTML = `<option value="" disabled selected>Falha: ${error.message || 'Erro de rede.'}</option>`;
        });
    }

    // Adiciona listener 'change' para data e barbeiro
    dataInput.addEventListener('change', buscarHorarios);
    barbeiroSelect.addEventListener('change', buscarHorarios);
});