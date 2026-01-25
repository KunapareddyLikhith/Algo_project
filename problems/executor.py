# problems/executor.py
import docker
import os
import tempfile
import time
from pathlib import Path

class CodeExecutor:
    """Handles code execution in Docker containers"""
    
    def __init__(self):
        self.client = docker.from_env()
        self.language_config = {
            'PYTHON': {
                'image': 'python:3.11-slim',
                'extension': '.py',
                'compile_cmd': None,
                'run_cmd': 'python solution.py',
            },
            'CPP': {
                'image': 'gcc:latest',
                'extension': '.cpp',
                'compile_cmd': 'g++ -o solution solution.cpp',
                'run_cmd': './solution',
            },
            'JAVA': {
                'image': 'openjdk:11',
                'extension': '.java',
                'compile_cmd': 'javac Solution.java',
                'run_cmd': 'java Solution',
            },
            'JAVASCRIPT': {
                'image': 'node:18-alpine',
                'extension': '.js',
                'compile_cmd': None,
                'run_cmd': 'node solution.js',
            }
        }
    
    def execute_code(self, code, language, test_cases, time_limit=1000, memory_limit=256):
        """
        Execute code against test cases
        
        Args:
            code: User's submitted code
            language: Programming language (PYTHON, CPP, JAVA, JAVASCRIPT)
            test_cases: List of test case objects
            time_limit: Time limit in milliseconds
            memory_limit: Memory limit in MB
        
        Returns:
            dict: Execution result with verdict, runtime, etc.
        """
        if language not in self.language_config:
            return {
                'verdict': 'CE',
                'error': f'Unsupported language: {language}'
            }
        
        config = self.language_config[language]
        
        # Create temporary directory for code
        with tempfile.TemporaryDirectory() as tmpdir:
            code_file = self._write_code_to_file(tmpdir, code, config['extension'], language)
            
            # Compile if needed
            if config['compile_cmd']:
                compile_result = self._compile_code(tmpdir, config['image'], config['compile_cmd'])
                if not compile_result['success']:
                    return {
                        'verdict': 'CE',
                        'error': compile_result['error'],
                        'test_cases_passed': 0,
                        'total_test_cases': len(test_cases)
                    }
            
            # Run against all test cases
            results = []
            passed = 0
            total_runtime = 0
            
            for i, test_case in enumerate(test_cases):
                result = self._run_test_case(
                    tmpdir, 
                    config['image'], 
                    config['run_cmd'],
                    test_case.input_data,
                    test_case.expected_output,
                    time_limit,
                    memory_limit
                )
                
                results.append(result)
                total_runtime += result.get('runtime', 0)
                
                if result['verdict'] == 'AC':
                    passed += 1
                elif result['verdict'] in ['TLE', 'MLE', 'RE']:
                    # Stop on first non-AC verdict
                    break
            
            # Determine final verdict
            if passed == len(test_cases):
                final_verdict = 'AC'
            elif any(r['verdict'] == 'TLE' for r in results):
                final_verdict = 'TLE'
            elif any(r['verdict'] == 'MLE' for r in results):
                final_verdict = 'MLE'
            elif any(r['verdict'] == 'RE' for r in results):
                final_verdict = 'RE'
            else:
                final_verdict = 'WA'
            
            return {
                'verdict': final_verdict,
                'runtime': total_runtime // len(test_cases) if results else 0,
                'test_cases_passed': passed,
                'total_test_cases': len(test_cases),
                'error': results[0].get('error', '') if results and results[0]['verdict'] != 'AC' else None
            }
    
    def _write_code_to_file(self, tmpdir, code, extension, language):
        """Write code to temporary file"""
        if language == 'JAVA':
            # Java requires class name to match filename
            filename = 'Solution.java'
        else:
            filename = f'solution{extension}'
        
        filepath = os.path.join(tmpdir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)
        return filepath
    
    def _compile_code(self, tmpdir, image, compile_cmd):
        """Compile code in Docker container"""
        try:
            result = self.client.containers.run(
                image=image,
                command=f'sh -c "{compile_cmd}"',
                volumes={tmpdir: {'bind': '/code', 'mode': 'rw'}},
                working_dir='/code',
                remove=True,
                network_disabled=True,
                mem_limit='256m',
                cpu_period=100000,
                cpu_quota=50000,  # 50% CPU
                stderr=True,
                stdout=True,
            )
            return {'success': True}
        except docker.errors.ContainerError as e:
            return {
                'success': False,
                'error': e.stderr.decode('utf-8') if e.stderr else str(e)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _run_test_case(self, tmpdir, image, run_cmd, input_data, expected_output, time_limit, memory_limit):
        """Run code against a single test case"""
        try:
            # Convert time limit to seconds
            timeout = time_limit / 1000.0
            
            start_time = time.time()

            # Write input to file
            input_file = os.path.join(tmpdir, 'input.txt')
            with open(input_file, 'w', encoding='utf-8') as f:
                f.write(input_data)
            
            result = self.client.containers.run(
                image=image,
                command=f'sh -c "{run_cmd} < input.txt"',  # ✅ Redirect input from file
                volumes={tmpdir: {'bind': '/code', 'mode': 'rw'}},
                working_dir='/code',
                remove=True,
                network_disabled=True,
                mem_limit=f'{memory_limit}m',
                cpu_period=100000,
                cpu_quota=50000,
                stderr=True,
                stdout=True,
            )
            
            end_time = time.time()
            runtime = int((end_time - start_time) * 1000)  # Convert to milliseconds
            
            # Get output
            output = result.decode('utf-8').strip() if isinstance(result, bytes) else str(result).strip()
            expected = expected_output.strip()
            
            # Compare output
            if output == expected:
                return {
                    'verdict': 'AC',
                    'runtime': runtime,
                    'output': output
                }
            else:
                return {
                    'verdict': 'WA',
                    'runtime': runtime,
                    'output': output,
                    'expected': expected,
                    'error': f'Expected: {expected}\nGot: {output}'
                }
        
        except docker.errors.ContainerError as e:
            # Runtime error
            error_msg = e.stderr.decode('utf-8') if e.stderr else str(e)
            return {
                'verdict': 'RE',
                'error': error_msg,
                'runtime' :0
            }
        except Exception as e:
            # Timeout or other error
            error_str = str(e).lower()
            if 'timeout' in error_str or 'time' in error_str:
                return {'verdict': 'TLE', 'error': 'Time Limit Exceeded','runtime':0}
            elif 'memory' in error_str:
                return {'verdict': 'MLE', 'error': 'Memory Limit Exceeded','runtime':0}
            else:
                return {'verdict': 'RE', 'error': str(e),'runtime':0}
    
    def cleanup(self):
        """Cleanup Docker resources"""
        try:
            # Remove stopped containers
            self.client.containers.prune()
        except Exception as e:
            print(f"Cleanup error: {e}")