# EN 시험002 같은-PC 정지: 소스 검토와 관찰 방식 선택 001

2026-11-11 · **SOURCE_REVIEW_ONLY** · xemu·게임 실행 없음, 기존 파일 수정 없음, 실행 승인 아님

## 1 입력

| 대상 | 식별 |
|---|---|
| 실제 관측 | `work/isolated_en_trial_002/OUTCOME.json` SHA-256 `9f3eab6e…bed04088` (기록값과 일치) |
| 사용된 probe | `work/isolated_en_trial_002/probe.py` SHA-256 `d949be25…dec7d554b` (기록값과 일치) |
| xemu 소스 | 공식 저장소 commit `fc24584ce88f0915ad7f04775bb7712c2e3f49ee`를 새로 shallow fetch. `accel/tcg/cpu-exec.c`는 로컬 `work/xemu_breakpoint_contract_001/official_source/accel__tcg__cpu-exec.c`와 바이트 동일 |

파일별 SHA-256과 행 번호는 `SOURCE_EVIDENCE.json`에 있다.

## 2 실제002에서 다시 확인한 사실

- probe는 시작 시 `qqemu.sstep`의 응답이 `0x7`인지 확인했고, 통과해야만 진행한다(`probe.py` 279행). 따라서 실제002에서 single-step 플래그는 `SSTEP_ENABLE|SSTEP_NOIRQ|SSTEP_NOTIMER`였다. 이것은 **관측된 사실**이다.
- 실패 직전 명령열: `m1f5592,3` → `z1,1f5592,1`(OK) → `s` → `T05thread:01;` → `g`.
- `0x1F5592`의 명령은 `83 C4 0C`(`ADD ESP,12`)이며, 실패 직전에 다시 읽어 동일함을 확인했다. 이 명령은 메모리 피연산자가 없어 #PF·#GP 같은 명령 예외를 낼 수 없다.
- `s` 뒤의 7개 레지스터는 직전 reader 정지(`c` 뒤의 `g`)와 모두 같다. 같은 run에서 앞선 15번의 `s`는 모두 `0x1F5595`, ESP+12로 정상 진행했다.
- 사용한 trap은 `Z1`(hw breakpoint 경로) 하나뿐이고, watchpoint(`Z2`–`Z4`)는 사용하지 않았다.

## 3 소스에서 확인한 경로

1. **single-step TB는 중단될 수 있다.** gdb single-step 중의 cflags는 `CF_NO_GOTO_TB|CF_NO_GOTO_PTR|CF_SINGLE_STEP|1`이며 `CF_NOIRQ`가 없다(`cpu-exec-common.c` 49–50). `CF_NOIRQ`가 없으면 TB 시작부에 `icount_decr.u32 < 0`이면 바로 빠져나가는 검사가 생성된다(`translator.c` 49–77).
2. **다른 스레드의 kick이 그 검사를 만족시킨다.** `cpu_handle_interrupt`가 `icount_decr.u16.high`를 0으로 지운 뒤(`cpu-exec.c` 819), `exit_request` 확인(`cpu-exec.c` 898) 이후 TB를 찾거나 번역하는 동안(`cpu-exec.c` 966–1005) 다른 스레드가 `tcg_handle_interrupt` → `qemu_cpu_kick` → `tcg_kick_vcpu_thread`로 high를 −1로 만들면(`tcg-accel-ops.c` 96–109, `cpus.c` 499–507, `cpu-exec.c` 774–788), 1-명령 TB는 명령을 실행하기 전에 `TB_EXIT_REQUESTED`로 돌아온다.
3. **그러면 PC를 TB 시작으로 되돌리고 EXCP_DEBUG를 만든다.** `tb_exit > TB_EXIT_IDX1`이면 PC를 TB 시작점으로 복원하고(`cpu-exec.c` 477–500), single-step 중이고 다른 예외가 없으면 `EXCP_DEBUG`로 루프를 빠져나간다(`cpu-exec.c` 507–510). gdbstub에는 일반 SIGTRAP 정지(`T05`)로 보인다.
4. **NOIRQ는 인터럽트 전달은 막지만 kick은 막지 않는다.** `SSTEP_NOIRQ`는 `cpu_exec_interrupt`에 넘기는 요청에서 `CPU_INTERRUPT_SSTEP_MASK`(HARD, POLL, SMI, NMI, MCE)를 지울 뿐이다(`cpu-exec.c` 852–855, `cpu-interrupt.h` 61–68). 장치 IRQ가 올라올 때의 kick 자체는 그대로 일어난다.

## 4 같은-PC 정지를 설명하는 후보의 정리

| 후보 | 판정 | 근거 |
|---|---|---|
| A. 명령 실행 전 TB 조기 종료 후 single-step debug 정지 | **소스로 가능, 관측과 양립** | 3절 1–4. 결과 상태는 실행 전과 동일 |
| B. `CPU_INTERRUPT_DEBUG` | **배제** | 이 인터럽트를 올리는 곳은 `watchpoint.c` 81 하나뿐이고, 실제002는 watchpoint를 쓰지 않았다 |
| C. 외부 IRQ·NMI·SMI 전달 | **배제** | 관측된 플래그 `0x7`로 마스크된다. 전달됐다면 EIP는 핸들러로, ESP는 push만큼 바뀌었어야 한다 |
| D. `ADD ESP,12`의 명령 예외 | **배제** | 메모리 피연산자가 없는 레지스터-즉시값 ADD는 fault를 낼 수 없다 |
| E. trap이 남아 있어 같은 PC에서 다시 정지 | **배제** | `z1` 제거가 `OK`로 확인됐다. 또 single-step 중에는 breakpoint 검사를 건너뛴다(`cpu-exec.c` 330–332) |
| F. 마스크 밖의 내부 인터럽트(SIPI·TPR·INIT/RESET) | 잔여, 근거 없음 | 단일 CPU Xbox에서 발생 근거가 없다. INIT/RESET이었다면 레지스터가 리셋됐을 것이다 |

**결론:** 실제002의 정지는 후보 A, 즉 **명령이 하나도 retire되지 않은 zero-progress step**과 일치하는 유일한 소스 경로다. `tb_exit`나 kick 출처를 기록하지 않았으므로 실제 kick 출처(어느 장치 스레드인지)는 특정하지 않는다. 16번 중 1번이라는 빈도는 kick이 짧은 lookup/번역 구간에 우연히 겹쳤다는 설명과 모순되지 않지만, 그 자체로 확률을 증명하지는 않는다.

이 정지는 게임 결함이나 에뮬레이터 결함으로 볼 근거가 없다. 소스가 의도한 동작이며, 주석(`cpu-exec.c` 503–506)대로 “명령을 실행하지 않은 single-step 정지”가 gdb 쪽에 보고될 수 있다. 001의 세 번째 실패도 같은 현상이었을 수 있지만 PC/ESP가 저장되지 않았으므로 **소급하지 않는다.**

## 5 관찰 방식 비교

| 방식 | 장점 | 비용·위험 |
|---|---|---|
| **(a) zero-progress 재-step (권장)** | 이미 쓰는 `s`/`g`만 사용, 명령 집합 확대 없음. 판정 조건이 소스로 닫힘 | 재시도 횟수·시간 상한 필요. 완전한 판정을 위해 7개가 아닌 **344-byte 전체 레지스터 패킷 비교** 필요 |
| (b) successor 임시 trap + `c` | single-step 경로 회피 | `c` 동안 IRQ가 전달돼 ISR·다른 경로가 끼어든다. “정확히 한 명령” 증거가 아님. trap 소유권·정리가 늘어남 |
| (c) reader를 ADD 뒤로 이동 | 없음 | 재무장을 위해 여전히 step이 필요하므로 같은 현상을 피하지 못함. stack offset 전부 재도출 필요 |

(c)는 문제를 해결하지 못하고, (b)는 보장을 약하게 만든다. **(a)를 권장한다.**

## 6 (a)의 판정 계약 초안

판정 조건이 소스로 닫히려면 다음을 모두 요구한다.

1. reader 정지 시 이미 요청하는 `g`의 **원시 344 bytes 전체**를 보존한다. 새 명령은 없다.
2. `s`가 `T05`로 돌아오고 같은 vCPU token이면, 이어서 받은 `g`를 다음 셋 중 하나로만 분류한다.
   - **STEP_OK:** EIP = pc+3, ESP = +12, 나머지 5개는 동일(현행 검사 그대로).
   - **ZERO_PROGRESS:** EIP = pc이고 344 bytes 전체가 reader 정지 때와 **바이트 동일**. EFLAGS·세그먼트·FPU/SSE 상태까지 같아야 한다. `ADD`는 ESP와 EFLAGS를 반드시 바꾸고 인터럽트 전달은 EIP/ESP를 바꾸므로, 전체 동일이면 명령이 retire되지 않았다고 판정할 수 있다.
   - 그 밖의 모든 경우는 현행대로 **terminal**로 끝낸다(STEP_WRONG_PC 등).
3. ZERO_PROGRESS면 trap을 제거한 상태 그대로 `s`를 다시 보낸다. 상한은 **site당 연속 3회, run 전체 8회**를 제안하며, 넘으면 `ZERO_PROGRESS_LIMIT`로 terminal 처리한다. 각 재시도는 기존 90초 협력적 예산과 deadline 검사를 그대로 통과해야 한다. trap 재삽입 후 `c`로 대신하지 않는다. single-step이 아닐 때는 같은 PC의 trap에 즉시 다시 걸린다.
4. 각 ZERO_PROGRESS를 event로 남긴다(원시 응답, 전체 레지스터 동일 여부, 재시도 순번). 기존 7개 레지스터 기록, control reply 보존, 같은 채널 소유권, 불확실한 control에서의 즉시 중단, handle 정리는 그대로 유지한다.
5. 추가 비용은 재시도 1회당 `s`+`g` 두 명령, wire 약 0.7 KB이며 메모리 읽기는 0 bytes다.

**fixture로 반드시 만들 시험:** 전체 동일 → 재-step 성공 / 전체 동일 3회 → LIMIT / EIP 동일·EFLAGS만 다름 → terminal / EIP=핸들러 → terminal / 재시도 중 deadline 초과 → terminal / vCPU token 변경 → terminal / reply 불확실 → terminal(재시도 금지).

## 7 이 문서가 주장하지 않는 것

실제 kick 출처, `tb_exit` 값, 001 실패 PC, EN 선택·dictionary 성공, 수정된 probe의 실제 동작. 이 문서는 새 실행 권한을 만들지 않으며, 소비된 002 패키지와 래퍼는 그대로 소비 상태다.
