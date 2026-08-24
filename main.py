"""
gestOS — Real-Time Hand Gesture Operating System Controller
Main Application Entry Point.
"""
import sys
import time
import cv2
from src.config import Config
from src.camera import CameraManager
from src.hand_tracker import HandTracker
from src.gesture_engine import GestureEngine
from src.os_controller import OSController
from src.performance import PerformanceMonitor
from src.calibration import CalibrationManager


def main():
    print("==========================================================")
    print("      gestOS — Real-Time Hand Gesture Control System      ")
    print("==========================================================")

    # 1. Initialize Configuration
    config = Config()
    config.load_from_json()

    # 2. Initialize Subsystems
    camera = CameraManager(
        camera_index=config.camera.index,
        width=config.camera.width,
        height=config.camera.height,
        fps=config.camera.fps,
        use_dshow=config.camera.use_dshow
    )

    if not camera.open():
        print("[FATAL] Unable to open camera. Exiting gestOS.")
        sys.exit(1)

    tracker = HandTracker(
        static_image_mode=False,
        max_num_hands=config.mediapipe.max_num_hands,
        min_detection_confidence=config.mediapipe.min_detection_confidence,
        min_tracking_confidence=config.mediapipe.min_tracking_confidence,
        model_complexity=config.mediapipe.model_complexity
    )

    gesture_engine = GestureEngine(config.gesture)
    os_controller = OSController(config)
    perf_monitor = PerformanceMonitor()
    calibration_mgr = CalibrationManager(config)

    system_active = True
    print("\n[Controls]")
    print("  ESC  : Emergency Stop Toggle (Enable/Disable OS Control)")
    print("  'd'  : Toggle Debug HUD Overlay")
    print("  'p'  : Toggle Ultra-Low Latency Performance Mode")
    print("  'c'  : Advance Interactive Calibration")
    print("  'q'  : Quit gestOS cleanly\n")

    try:
        while True:
            # --- STEP A: Frame Acquisition ---
            t_cap_start = time.time()
            ret, frame = camera.read_latest(copy=False)
            t_cap_end = time.time()
            capture_ms = (t_cap_end - t_cap_start) * 1000.0

            if not ret or frame is None:
                time.sleep(0.001)
                continue

            cam_h, cam_w, _ = frame.shape

            # --- STEP B: Vision & Hand Tracking ---
            t_det_start = time.time()
            processed_hands, frame_annotated = tracker.process(
                frame,
                draw_debug=(config.system.debug and not config.system.performance_mode)
            )
            t_det_end = time.time()
            detect_ms = (t_det_end - t_det_start) * 1000.0

            # --- STEP C: Gesture Engine & State Machine ---
            t_gest_start = time.time()
            active_gesture_str = "NONE"
            active_state_str = "IDLE"
            action_name = None

            if processed_hands and system_active:
                for hand in processed_hands:
                    gesture_payload = gesture_engine.process_hand(hand, cam_w, cam_h)
                    
                    active_gesture_str = gesture_payload["gesture_type"].name
                    active_state_str = gesture_payload["gesture_state"].name

                    # --- STEP D: OS Action Dispatch ---
                    t_act_start = time.time()
                    action_name = os_controller.dispatch_gesture_action(gesture_payload, cam_w, cam_h)
                    t_act_end = time.time()
                    action_ms = (t_act_end - t_act_start) * 1000.0
            else:
                gesture_engine.reset()
                os_controller.release_all()
                action_ms = 0.0

            t_gest_end = time.time()
            gesture_ms = (t_gest_end - t_gest_start) * 1000.0 - action_ms

            # --- STEP E: Performance Benchmarking & HUD ---
            perf_monitor.tick_frame()
            perf_monitor.set_timings(capture_ms, detect_ms, gesture_ms, action_ms)

            disp_frame = frame_annotated if frame_annotated is not None else frame

            if config.system.debug and not config.system.performance_mode:
                display_str = action_name if action_name else active_gesture_str
                perf_monitor.render_hud(disp_frame, display_str, active_state_str)

                if not system_active:
                    cv2.putText(
                        disp_frame,
                        "*** EMERGENCY STOP ACTIVE — OS CONTROL DISABLED ***",
                        (30, cam_h - 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 0, 255),
                        2
                    )

            # Display Video Output
            cv2.imshow("gestOS Controller", disp_frame)

            # --- STEP F: User Inputs & Hotkeys ---
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("[gestOS] Shutdown signal received.")
                break

            elif key == config.system.emergency_key:  # ESC key
                system_active = not system_active
                os_controller.release_all()
                print(f"[gestOS] Emergency Stop Toggled -> OS Control Active: {system_active}")

            elif key == ord('d'):
                config.system.debug = not config.system.debug
                print(f"[gestOS] Debug HUD Toggled -> {config.system.debug}")

            elif key == ord('p'):
                new_perf = not config.system.performance_mode
                config.set_performance_mode(new_perf)
                os_controller.update_config(config)
                print(f"[gestOS] Performance Mode Toggled -> {new_perf}")

            elif key == ord('c'):
                if not calibration_mgr.is_calibrating:
                    calibration_mgr.start_calibration()
                else:
                    calibration_mgr.next_step()

    except KeyboardInterrupt:
        print("\n[gestOS] Interrupted by user (Ctrl+C).")

    finally:
        print("[gestOS] Performing clean resource release...")
        os_controller.release_all()
        camera.release()
        tracker.close()
        cv2.destroyAllWindows()
        print("[gestOS] Shutdown complete.")


if __name__ == "__main__":
    main()