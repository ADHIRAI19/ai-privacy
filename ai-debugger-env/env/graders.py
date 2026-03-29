import ast
import sys
import io
from typing import Dict, Any, Tuple
from .tasks import TASKS, get_task, format_test_case

class Grader:
    @staticmethod
    def grade_easy(action: Dict[str, Any], task_id: str) -> float:
        """Rule-based grading for easy syntax task."""
        task = TASKS[task_id]
        score = 0.0
        
        if action.get('bug_type') == task['bug_type']:
            score += 0.4
        if action.get('explanation', '').lower().__contains__('colon') or 'syntax' in action.get('explanation', '').lower():
            score += 0.3
        if 'fixed_code' in action and task['expected_code'].strip() in action['fixed_code'].strip():
            score += 0.3
        
        return min(score, 1.0)

    @staticmethod
    def grade_medium(action: Dict[str, Any], task_id: str) -> float:
        """Partial scoring for medium task."""
        task = TASKS[task_id]
        score = 0.0
        
        if action.get('bug_type') == task['bug_type']:
            score += 0.3
        if 'range(n' in action.get('explanation', '') or 'off-by-one' in action.get('explanation', '').lower():
            score += 0.3
        if 'fixed_code' in action:
            fixed_code = action['fixed_code'].strip()
            expected = task['expected_code'].strip()
            if 'range(n+1)' in fixed_code and score >= 0.6:
                score += 0.4
        
        return min(score, 1.0)

    @staticmethod
    def grade_hard(action: Dict[str, Any], task_id: str) -> float:
        """Execute test cases on fixed code."""
        task = TASKS[task_id]
        score = 0.0
        total_tests = len(task['test_cases'])
        
        if not total_tests:
            return 0.0
        
        if action.get('bug_type') == task['bug_type']:
            score += 0.2
        
        if 'fixed_code' not in action:
            return score
        
        fixed_code = action['fixed_code']
        
        # Capture stdout and exec safely
        old_stdout = sys.stdout
        sys.stdout = captured = io.StringIO()
        
        passed = 0
        for test_code, expected in task['test_cases']:
            try:
                exec(fixed_code)
                exec(test_code)
                # Simplified check - in production use proper test runner
                result = eval(test_code.split('assert')[1].split('==')[1].strip() if '==' in test_code else 'True')
                if result:
                    passed += 1
            except:
                pass
        
        sys.stdout = old_stdout
        
        if passed / total_tests >= 1.0:
            score += 0.8
        elif passed / total_tests >= 0.5:
            score += 0.4
        
        return min(score, 1.0)

    @staticmethod
    def get_grader(task_id: str):
        graders = {
            'easy': Grader.grade_easy,
            'medium': Grader.grade_medium,
            'hard': Grader.grade_hard
        }
        return graders.get(task_id, lambda a, t: 0.0)
