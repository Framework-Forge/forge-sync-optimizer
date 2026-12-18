# Forge Sync Optimizer

O Forge Hub 1.1.26 ou superior consulta o arquivo `profiles.json` na branch `main` de Framework-Forge/forge-sync-optimizer. O catálogo identifica DLLs Windows Legacy por SHA-256. A versão exibida dentro de uma DLL pode ser anterior ao número do artefato que a distribui.

O Hub calcula o perfil escolhido na máquina do administrador e verifica o SHA-256 final. O gerador confere quatro trechos únicos na mesma posição relativa e altera três bytes. Os perfis de 25 e 10 ms mantêm o divisor 4 e a distância original. A redução do intervalo pode aumentar a carga e o tráfego. Teste em jogo antes de usar em produção.

## Preparar outra versão

1. No GitHub Actions, escolha **Preparar perfis Forge** e informe as builds separadas por espaço. Deixe vazio para verificar a última build Windows Legacy.
2. Baixe o resultado **catalogo-para-revisao**. Se os trechos não forem reconhecidos, revise o código oficial e a nova DLL. Nesse caso, o reconhecimento no Hub também poderá exigir atualização.
3. Revise as diferenças de `profiles.json`, teste a aplicação e a restauração numa cópia, depois publique o catálogo na raiz da branch main. Preserve as versões anteriores para restauração. A ação não publica mudanças sozinha.
4. Reabra o Hub. O catálogo remoto complementa o incluído no aplicativo. O servidor precisa estar parado durante a troca.

## Preparação local

Use Python 3.13 e execute na raiz do repositório.

```powershell
python -m pip install py7zr==1.1.3
python -m unittest test_profiles
python forge_profiles.py 38787 38788 38790
```

A saída fica em `build-forge/`. As DLLs de teste ficam fora do Git. Para uma nova build com estrutura conhecida, publique apenas o catálogo revisado. O projeto C++ abaixo é o original de juliantsu, preservado como referência. O fluxo Forge utiliza o gerador Python e o aplicador do Hub.

---

# FiveM Sync Delay Patcher

This tool references citizenfx/fivem#1521 for context.

This utility allows FiveM server owners to modify the sync delay values in the `citizen-server-state-fivesv.dll` file, giving you control over how quickly entities (especially players) are synchronized across the network.

## Purpose

By adjusting sync delay values, you can:
- Improve responsiveness for combat-focused servers
- Increase headshot registration accuracy
- Reduce the delay between player actions and their effects
- Customize synchronization behavior based on your server's specific needs

## Usage

1. Run the application
2. Enter the path to your `citizen-server-state-fivesv.dll` file
3. Specify your desired sync delay value (default is 50ms)
4. Set a sync delay divisor (must be a power of 2, default is 4)
5. Optionally modify the lowest sync delay distance threshold (default 1225.0f)

## Benefits

This tool is particularly useful for:
- Headshot/one-shot servers where precise hit registration is critical
- Combat-focused roleplay servers
- Competitive PvP environments
- Any server where reducing network latency improves gameplay

## Proof of concept
With this tool, you can also counteract certain movement glitches - such as the speedboosting shown below - or other sync related issues

High sync delay (50ms):

https://github.com/user-attachments/assets/891a38c0-3971-4922-af4b-8579ee26ce83

Really low sync delay (0ms) - not recommended for larger servers

https://github.com/user-attachments/assets/5128622d-a25f-4cbf-ad89-918b9de65d9a



## Technical Details

This patcher modifies the compiled code implementing the sync delay logic from FiveM's server code:

See (https://github.com/citizenfx/fivem/blob/5042a3d4a57ac0924828b9a6fa13d62ab2ad3f34/code/components/citizen-server-impl/src/state/ServerGameState.cpp#L1267)
```cpp
// Source: https://github.com/citizenfx/fivem/blob/5042a3d4a57ac0924828b9a6fa13d62ab2ad3f34/code/components/citizen-server-impl/src/state/ServerGameState.cpp#L1267
auto syncDelay = 50ms; // <-- This is the default value we're patching

// Various conditions that modify the sync delay based on distance and entity type
// ...

if (dist < 35.0f * 35.0f) // <-- This distance threshold (1225.0f) can also be modified
{
    syncDelay /= 4; // <-- This divisor can be customized
}
```

## The tool allows you to customize:
- The base sync delay (default: 50ms)
- The divisor for nearby entities (default: 4)
- The distance threshold for applying the reduced sync delay (default: 35.0f * 35.0f = 1225.0f)

## Notes
- Lower sync delay values may increase network traffic
- Always backup your original DLL file before patching
- Values should be balanced according to your server's performance capabilities
- This tool modifies compiled code, use at your own risk
- Following the rejection of citizenfx/fivem#1521, this tool was created to implement the functionality by directly patching the compiled binary.
